"""Fonte única dos números do pôster: outputs/agregados/*.csv (pós-supressão).

`fatos()` resolve poster/fatos.json em textos formatados; `series()` resolve uma figura de
poster/figuras.json em categorias e valores. Célula suprimida, ausente ou ambígua levanta erro.
"""
from __future__ import annotations

import json
from functools import lru_cache

import pandas as pd

from src import config as C

TEXTO = ["painel", "metrica", "estrato_1", "valor_1", "estrato_2", "valor_2", "unidade", "tipo"]


@lru_cache(maxsize=None)
def tabela(nome: str) -> pd.DataFrame:
    df = pd.read_csv(C.AGREG / f"{nome}.csv", dtype={c: str for c in TEXTO})
    df["suprimido"] = df["suprimido"].astype(str).str.lower().eq("true")
    return df


def linha(nome: str, filtro: dict) -> pd.Series:
    """Única linha de `nome` que satisfaz `filtro` (comparação como texto)."""
    df = tabela(nome)
    sel = pd.Series(True, index=df.index)
    for col, val in filtro.items():
        sel &= df[col].astype(str) == str(val)
    achadas = df[sel]
    if len(achadas) != 1:
        raise ValueError(f"{nome} {filtro}: {len(achadas)} linhas (esperado 1)")
    r = achadas.iloc[0]
    if r["suprimido"]:
        raise ValueError(f"{nome} {filtro}: célula suprimida (n < {C.N_MIN}) não pode ir ao pôster")
    return r


# ---------- formatação pt-BR ----------
def _num(v: float, casas: int) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float, casas: int = 1) -> str:
    return _num(v * 100, casas) + "%"


def milhar(v: float) -> str:
    return _num(round(v), 0)


def brl(v: float) -> str:
    return "R$ " + _num(v, 0)


FORMATOS = {"pct1": lambda v: pct(v, 1), "pct2": lambda v: pct(v, 2), "milhar": milhar, "brl": brl}


def _max_dif_pp(nome: str, metricas: list[str], estratos: list[str] | None = None) -> str:
    df = tabela(nome)
    if estratos:
        df = df[df.estrato_1.isin(estratos)]
    a, b = (df[(df.metrica == m) & ~df.suprimido].set_index(["estrato_1", "valor_1"])["estimativa"] for m in metricas)
    dif = (a - b).abs().dropna()
    return _num(dif.max() * 100, 1)


def formatar(spec: dict) -> str:
    fmt = spec["formato"]
    if fmt == "max_dif_pp":
        return _max_dif_pp(spec["tabela"], spec["metricas"], spec.get("estratos"))
    r = linha(spec["tabela"], spec["filtro"])
    if fmt == "ic_pct1":
        return f"{_num(r.ic_inf * 100, 1)}–{pct(r.ic_sup, 1)}"
    if fmt == "iqr_brl":
        return f"{brl(r.ic_inf)}–{brl(r.ic_sup)}"
    return FORMATOS[fmt](float(r[spec.get("campo", "estimativa")]))


def _ler(nome: str) -> dict:
    d = json.loads((C.POSTER_CFG / nome).read_text(encoding="utf-8"))
    return {k: v for k, v in d.items() if not k.startswith("_")}


def fatos() -> dict[str, str]:
    """{nome: texto formatado} para todos os fatos de poster/fatos.json."""
    return {nome: formatar(spec) for nome, spec in _ler("fatos.json").items()}


def figuras() -> dict:
    return _ler("figuras.json")


def series(fig: dict) -> list[dict]:
    """Uma entrada por série: {nome, cor, rotulos, valores: [float], textos: [str], cores: [str]}."""
    fmt = FORMATOS[fig["formato"]]
    defs = fig.get("series") or [{"nome": "Proporção", "filtro": {}, "cor": fig.get("cor", "navy"), "rotulos": True}]
    out = []
    for s in defs:
        valores, cores = [], []
        for cat in fig["categorias"]:
            filtro = {**fig.get("filtro", {}), **s.get("filtro", {}),
                      **{k: v for k, v in cat.items() if k not in ("rotulo", "cor")}}
            valores.append(float(linha(fig["tabela"], filtro)["estimativa"]))
            cores.append(cat.get("cor", s["cor"]) if len(defs) == 1 else s["cor"])
        out.append({"nome": s["nome"], "cor": s["cor"], "rotulos": s.get("rotulos", True),
                    "valores": valores, "textos": [fmt(v) for v in valores], "cores": cores})
    return out
