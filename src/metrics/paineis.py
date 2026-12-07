"""Camada 2 — Métricas por painel (METODO §4). Cada função devolve linhas no contrato do METODO §7.

`gerar()` calcula tudo, aplica a supressão (camada 3) e grava outputs/agregados/<tabela>.csv.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config as C
from src.disclosure import supressao
from src.metrics.estat import linha, medianas, padronizada, poisson_taxa, proporcoes

CAT = {
    "faixa_etaria": C.ORDEM_FAIXA, "faixa_aih": C.ORDEM_FAIXA, "regiao_res": C.ORDEM_REGIAO,
    "raca_cor": C.ORDEM_RACA, "sexo": ["Feminino", "Masculino"],
}
DIM_ROTULO = {"faixa_etaria": "Faixa etária", "sexo": "Sexo", "raca_cor": "Raça/cor", "regiao_res": "Região",
              "tipo_icp": "Tipo de angioplastia", "polifarmacia_pre": "Polifarmácia prévia (CEAF)"}


def _ler():
    P = C.PROC
    return {n: pd.read_parquet(P / f"{n}.parquet") for n in
            ["paciente", "aih", "pos_alta_principal", "pos_alta_sens", "pos_icp_principal", "pos_icp_sens"]}


def _composicao(df: pd.DataFrame, dim: str, painel: str, metrica: str, unidade: str) -> list[dict]:
    n = len(df)
    out = []
    for v, k in df[dim].value_counts(dropna=False).items():
        from src.metrics.estat import wilson
        p, li, ls = wilson(int(k), n)
        out.append(linha(painel, metrica, DIM_ROTULO.get(dim, dim), v, "", "", int(k), n, p, li, ls, unidade, "proporcao"))
    return out


def kpis(d) -> list[dict]:
    pac, aih = d["paciente"], d["aih"]
    out = [linha("K", "n_pacientes", "total", "Total", "", "", len(pac), np.nan, len(pac), np.nan, np.nan, "paciente", "contagem"),
           linha("K", "n_aih", "total", "Total", "", "", len(aih), np.nan, len(aih), np.nan, np.nan, "AIH", "contagem")]
    out += proporcoes(aih, "obito", "K", "letalidade_aih", "AIH")
    out += medianas(aih, "valor", "K", "valor_mediano", "R$ por AIH")
    out += proporcoes(aih, "angio", "K", "prop_icp", "AIH")
    out += medianas(aih, "valor", "K", "valor_mediano_icp", "R$ por AIH", "angio")
    return out


def d1_volume(d) -> list[dict]:
    aih = d["aih"]
    out = []
    for (ano, sub), g in aih.groupby(["ano", "subtipo"]):
        out.append(linha("P1", "volume", "ano", int(ano), "subtipo", sub, len(g), np.nan, len(g), np.nan, np.nan, "AIH", "contagem"))
    return out


def d1_valor(d) -> list[dict]:
    aih = d["aih"]
    return (medianas(aih, "valor", "P1b", "valor", "R$ por AIH", "subtipo")
            + medianas(aih, "diarias", "P1b", "diarias", "diárias por AIH", "subtipo")
            + proporcoes(aih, "uti", "P1b", "uti", "AIH", "subtipo")
            + proporcoes(aih, "angio", "P1b", "prop_icp", "AIH")
            + medianas(aih, "valor", "P1b", "valor_icp", "R$ por AIH", "angio"))


def h3_perfil(d) -> list[dict]:
    pac = d["paciente"]
    out = []
    for dim in ["faixa_etaria", "sexo", "raca_cor"]:
        out += _composicao(pac, dim, "P2", "perfil", "paciente")
    return out


def h3_morbidade(d) -> list[dict]:
    pac = d["paciente"].copy()
    rot = {"hipertensao": "Hipertensão (I10–I15)", "diabetes": "Diabetes (E10–E14)",
           "outras_cardiacas": "Outras cardíacas (I30–I52)", "cerebrovascular": "Cerebrovascular (I60–I69)",
           "arterial": "Arterial periférica (I70–I79)"}
    out = []
    for col, r in rot.items():
        for row in proporcoes(pac, col, "P2b", "condicao", "paciente"):
            row.update(estrato_1="Condição", valor_1=r)
            out.append(row)
    pac["polifarmacia"] = pd.cut(pac["n_med_ceaf"], [-1, 0, 1, 4, 10_000], labels=["Nenhum", "1", "2–4", "5 ou mais"])
    out += [{**r, "estrato_1": "Medicamentos no CEAF"} for r in _composicao(pac, "polifarmacia", "P2b", "polifarmacia", "paciente")]
    return out


def h9_uf(d) -> list[dict]:
    aih = d["aih"]
    out = []
    out += proporcoes(aih, "obito", "P3", "letalidade", "AIH", "uf_res")
    out += proporcoes(aih.dropna(subset=["uf_hosp"]), "interestadual", "P3", "interestadual", "AIH", "uf_res")
    out += medianas(aih, "valor", "P3", "valor", "R$ por AIH", "uf_res")
    return out


def h9_fluxo(d) -> list[dict]:
    aih = d["aih"].copy()
    aih["regiao_hosp"] = aih["regiao_hosp"].fillna("Sem informação")
    out = []
    for r, g in aih.groupby("regiao_res"):
        n = len(g)
        # ordem estável (contagem decrescente, depois nome): o CSV sai idêntico a cada execução
        for h, k in g["regiao_hosp"].value_counts().sort_index().sort_values(ascending=False, kind="stable").items():
            from src.metrics.estat import wilson
            p, li, ls = wilson(int(k), n)
            out.append(linha("P3b", "fluxo", "regiao_res", r, "regiao_hosp", h, int(k), n, p, li, ls, "AIH", "proporcao"))
    return out


def h9_desloc(d) -> list[dict]:
    aih = d["aih"].dropna(subset=["uf_hosp"])
    out = []
    for flag, rot in [("intermunicipal", "Outro município"), ("interestadual", "Outra UF")]:
        out += [{**r, "estrato_1": "Total", "estrato_2": "deslocamento", "valor_2": rot}
                for r in proporcoes(aih, flag, "P3b", "deslocamento", "AIH")]
        for r in proporcoes(aih, flag, "P3b", "deslocamento", "AIH", "regiao_res"):
            r.update(estrato_1="Região", estrato_2="deslocamento", valor_2=rot)
            out.append(r)
    return out


def d2_regiao(d) -> list[dict]:
    aih = d["aih"]
    out = []
    for row in proporcoes(aih, "obito", "P4", "letalidade", "AIH", "regiao_res"):
        row.update(estrato_2="tipo", valor_2="Bruta")
        out.append(row)
    pad = padronizada(aih, "obito", "regiao_res", ["faixa_aih", "sexo"])
    for _, r in pad.iterrows():
        out.append(linha("P4", "letalidade", "regiao_res", r["grupo"], "tipo", "Padronizada", r["k"], r["n"],
                         r["taxa"], r["li"], r["ls"], "AIH", "proporcao",
                         "" if r["estimavel"] else "não estimável (estrato vazio)"))
    return out


def d2_indice(d) -> list[dict]:
    idx = d["aih"].query("ordem == 1")
    return proporcoes(idx, "obito", "D2b", "letalidade_indice", "paciente") + \
        proporcoes(idx, "obito", "D2b", "letalidade_indice", "paciente", "regiao_res")


def d2_perfil(d) -> list[dict]:
    return proporcoes(d["aih"], "obito", "P4b", "letalidade", "AIH", "faixa_aih", "sexo")


def h9_apac(d) -> list[dict]:
    pa = d["pos_alta_principal"]
    out = []
    for flag, rot in [("clop_win", "Clopidogrel"), ("atorva_win", "Atorvastatina")]:
        for row in proporcoes(pa, flag, "P5", "apac_janela", "paciente"):
            row.update(estrato_1="Total", estrato_2="farmaco", valor_2=rot)
            out.append(row)
    for dim in ["regiao_res", "sexo", "faixa_etaria", "raca_cor"]:
        for flag, rot in [("clop_win", "Clopidogrel"), ("atorva_win", "Atorvastatina")]:
            for row in proporcoes(pa, flag, "P5", "apac_janela", "paciente", dim):
                row.update(estrato_1=DIM_ROTULO[dim], estrato_2="farmaco", valor_2=rot)
                out.append(row)
    return out


def h8_icp(d) -> list[dict]:
    out = []
    for cen in ["principal", "sens"]:
        ic = d[f"pos_icp_{cen}"].assign(
            sem_clop=lambda x: ~x["clop_win"],
            polifarmacia_pre=lambda x: pd.cut(x["n_med_ceaf_pre"], [-1, 0, 1, 4, 10_000],
                                              labels=["Nenhum", "1", "2–4", "5 ou mais"]).astype(str),
        )
        for metrica, base in [("sem_clop", ic), ("sem_clop_novos", ic[~ic["clop_prior"]])]:
            out += [{**r, "estrato_1": "Total"} for r in
                    proporcoes(base, "sem_clop", "P6", metrica if cen == "principal" else metrica + "_sens", "paciente")]
            for dim in ["regiao_res", "sexo", "faixa_etaria", "raca_cor", "tipo_icp", "polifarmacia_pre"]:
                for row in proporcoes(base, "sem_clop", "P6", metrica if cen == "principal" else metrica + "_sens", "paciente", dim):
                    row.update(estrato_1=DIM_ROTULO[dim])
                    out.append(row)
    return out


def h8_persistencia(d) -> list[dict]:
    out = []
    cortes = {
        "principal": [("3 meses", "clop_win", "2025-08-31"), ("6 meses", "clop_6m", "2025-05-31"), ("12 meses", "clop_12m", "2024-11-30")],
        "sens": [("3 meses", "clop_win", "2025-05-31"), ("6 meses", "clop_6m", "2025-02-28"), ("12 meses", "clop_12m", "2024-08-31")],
    }
    for cen in ["principal", "sens"]:
        ic = d[f"pos_icp_{cen}"].copy()
        ic["alta"] = pd.to_datetime(ic["alta"])
        met = "persistencia_clop" if cen == "principal" else "persistencia_clop_sens"
        for rot, col, dt_max in cortes[cen]:
            sub = ic[ic["alta"] <= pd.Timestamp(dt_max)]
            for r in proporcoes(sub, col, "P6b", met, "paciente"):
                r.update(estrato_1="Horizonte", valor_1=rot, estrato_2="Total", valor_2="Total")
                out.append(r)
            for r in proporcoes(sub, col, "P6b", met, "paciente", "regiao_res"):
                r.update(estrato_2=r["estrato_1"], valor_2=r["valor_1"], estrato_1="Horizonte", valor_1=rot)
                out.append(r)
    return out


def h8_desloc(d) -> list[dict]:
    out = []
    for cen in ["principal", "sens"]:
        ic = d[f"pos_icp_{cen}"].dropna(subset=["intermunicipal"]).assign(
            sem_clop=lambda x: ~x["clop_win"],
            desloc=lambda x: np.where(x["intermunicipal"], "Outro município", "Mesmo município"),
        )
        met = "sem_clop_desloc" if cen == "principal" else "sem_clop_desloc_sens"
        for r in proporcoes(ic, "sem_clop", "P6c", met, "paciente", "desloc"):
            r.update(estrato_1="Deslocamento")
            out.append(r)
    return out


def _taxas(g: pd.DataFrame, painel, metrica, v1, cen) -> dict:
    ev, pm = float(g["evento"].sum()), float(g["pessoa_meses"].sum())
    t, li, ls = poisson_taxa(ev, pm)
    r = linha(painel, metrica, "grupo", v1, "cenario", "Principal" if cen == "principal" else "Sensibilidade",
              ev, pm, t, li, ls, "reinternações por 100 pessoas-mês", "taxa")
    r["n_pacientes"] = len(g)
    return r


def x_ceaf(d) -> tuple[list[dict], list[dict]]:
    braco, dose = [], []
    for cen in ["principal", "sens"]:
        pa = d[f"pos_alta_{cen}"]
        base = pa[pa["clop_win"] & ~pa["clop_prior"] & ~pa["atorva_prior"] & ~pa["evento_janela"]]
        for v, g in base.groupby("atorva_win"):
            braco.append(_taxas(g, "P7", "reint_aguda", "(1,1) Clopidogrel + Atorvastatina" if v else "(1,0) Apenas clopidogrel", cen))
        for v, g in base[base["atorva_win"]].groupby("faixa_dose"):
            dose.append(_taxas(g, "P7b", "reint_aguda", v, cen))
    return braco, dose


TABELAS = {
    "K_kpis.csv": kpis,
    "D1_volume_ano.csv": d1_volume,
    "D1_valor_permanencia.csv": d1_valor,
    "H3_perfil.csv": h3_perfil,
    "H3_morbidade.csv": h3_morbidade,
    "H9_uf.csv": h9_uf,
    "H9_fluxo.csv": h9_fluxo,
    "H9_deslocamento.csv": h9_desloc,
    "D2_letalidade_regiao.csv": d2_regiao,
    "D2_letalidade_indice.csv": d2_indice,
    "D2_letalidade_perfil.csv": d2_perfil,
    "H9_apac.csv": h9_apac,
    "H8_icp.csv": h8_icp,
    "H8_persistencia.csv": h8_persistencia,
    "H8_deslocamento.csv": h8_desloc,
}


def gerar() -> dict:
    C.AGREG.mkdir(parents=True, exist_ok=True)
    d = _ler()
    saidas, erros = {}, {}
    blocos = {nome: f(d) for nome, f in TABELAS.items()}
    for nome, linhas in blocos.items():
        df = pd.DataFrame(linhas)
        if "n_pacientes" not in df:
            df["n_pacientes"] = np.nan
        df = supressao.aplicar(df)
        e = supressao.verificar(df)
        if e:
            erros[nome] = e
        df.to_csv(C.AGREG / nome, index=False, encoding="utf-8")
        saidas[nome] = df
    return {"tabelas": saidas, "erros": erros}


if __name__ == "__main__":
    r = gerar()
    for k, v in r["tabelas"].items():
        print(f"{k:32s} linhas={len(v):4d} suprimidas={int(v['suprimido'].sum())}")
    print("ERROS:", r["erros"] or "nenhum")
