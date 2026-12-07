"""Validação do dashboard: cada gráfico contra seu CSV de origem.

Confere, por painel: (1) toda estimativa não suprimida do CSV aparece em algum traço;
(2) nenhum traço mostra valor que não está no CSV; (3) células suprimidas aparecem como "n<10";
(4) cada estado do menu define o formato completo do eixo (sem herdar unidade do estado anterior);
(5) título de eixo e legenda presentes; (6) nenhum marcador "[A VALIDAR]" no HTML final.
Uso: uv run --with-requirements requirements.txt python -I -c "import sys; sys.path.insert(0,'.'); from src.dashboard.validar import main; main()"
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import yaml

from src import config as C
from src.dashboard.graficos import TIPOS

CHAVES_EIXO = {"tickformat", "tickprefix", "type"}


def _valores_tracos(fig) -> list[float]:
    out = [float(sh.x0) for sh in fig.layout.shapes or [] if sh.x0 is not None and sh.x0 == sh.x1]  # linha do Total
    for t in fig.data:
        if t.text is not None and not isinstance(t.text, str) and len(t.text) and all(str(x) == "n<10" for x in t.text):
            continue  # marcador de célula suprimida (comprimento fixo, não é estimativa)
        if t.type == "choropleth":
            if t.name != "suprimido":
                out += list(t.z)
            continue
        if t.type == "funnel":
            out += list(t.x)
            continue
        if t.type == "pie":
            out += [sum(t.values), t.values[list(t.labels).index("Com angioplastia")]]
            continue
        if t.type == "bar":
            out += list(t.x if t.orientation == "h" else t.y)
        elif t.type == "scatter" and t.mode in ("markers", "lines+markers", "lines+markers+text"):
            out += list(t.x if isinstance(t.x[0] if len(t.x) else 0, float) and t.error_x and t.error_x.array is not None else t.y)
    return [float(v) for v in out if v is not None and not (isinstance(v, float) and np.isnan(v))]


def validar_painel(p: dict, T: dict) -> list[str]:
    erros = []
    df = pd.read_csv(C.AGREG / p["tabela"])
    if p.get("so_serie"):
        df = df[df["valor_2"] == p["so_serie"]]
    if p.get("metrica"):
        df = df[df["metrica"] == p["metrica"]]
    fig = TIPOS[p["grafico"]](df, p, T)
    if p.get("outros_fatores"):
        from src.dashboard.graficos import outros_fatores
        for _, f in outros_fatores(df, p, T):
            fig.add_traces(f.data)
        p = {**p, "filtro_dimensao": list(p.get("filtro_dimensao", [])) + list(p["outros_fatores"])}
    if p["grafico"] == "funil_jornada":
        h8 = pd.read_csv(C.AGREG / "H8_persistencia.csv")
        h8_tot = h8[(h8["metrica"] == "persistencia_clop") & (h8["valor_2"] == "Total")].set_index("valor_1")
        k_idx = df.set_index("metrica")
        if p.get("etapas") == "internacoes":
            esperado_funil = np.array([float(k_idx.loc["n_aih", "estimativa"]),
                                       float(k_idx.loc["prop_icp", "numerador"])])
        else:
            esperado_funil = np.array([
                float(k_idx.loc["n_pacientes", "estimativa"]),
                float(h8_tot.loc["3 meses", "denominador"]),
                float(h8_tot.loc["3 meses", "numerador"]),
                float(h8_tot.loc["12 meses", "numerador"]),
            ])
        vistos = np.array(_valores_tracos(fig))
        if not np.allclose(sorted(vistos), sorted(esperado_funil), rtol=1e-6):
            erros.append("valores do funil divergem de K_kpis.csv / H8_persistencia.csv")
        if not any(t.type == "pie" for t in fig.data) and not fig.layout.xaxis.title.text:
            erros.append("eixo de valor sem título")
        return erros
    if p["grafico"] in ("barras_h", "pontos_dim", "halteres", "empilhada_100") and p.get("filtro_dimensao"):
        from src.dashboard.graficos import DIM_CHAVE
        dims = [DIM_CHAVE.get(x, x) for x in p["filtro_dimensao"]]
        df = df[df["estrato_1"].isin(dims + ["Total"])]
    if p.get("filtro_metrica"):
        df = df[df["metrica"].isin(p["filtro_metrica"])]
    esperado = df.loc[~df["suprimido"], "estimativa"].astype(float).to_numpy()
    vistos = np.array(_valores_tracos(fig))
    log_cor = any((t.type == "scatter" and t.marker is not None and t.marker.colorbar is not None
                   and t.marker.colorbar.title is not None and "log" in str(t.marker.colorbar.title.text))
                  or (t.type == "choropleth" and t.colorbar is not None and t.colorbar.title is not None
                      and "log" in str(t.colorbar.title.text)) for t in fig.data)
    comparar = np.concatenate([vistos, 10 ** vistos[vistos <= 0]]) if log_cor else vistos
    faltam = [v for v in esperado if not np.isclose(comparar, v, rtol=1e-6, atol=1e-9).any()]
    if faltam:
        erros.append(f"{len(faltam)} estimativa(s) do CSV fora do gráfico, ex.: {faltam[:3]}")
    if p["grafico"] != "mapa_uf":
        sobram = [v for v in vistos if not np.isclose(esperado, v, rtol=1e-6, atol=1e-9).any()]
        if sobram:
            erros.append(f"{len(sobram)} valor(es) no gráfico que não estão no CSV, ex.: {sobram[:3]}")
    if df["suprimido"].any():
        textos = " ".join(str(getattr(t, "text", None) or getattr(t, "hovertext", "")) for t in fig.data)
        textos += " ".join(str(a.text) for a in fig.layout.annotations or [])
        if "n<10" not in textos:
            erros.append("há células suprimidas mas nenhum rótulo 'n<10'")
    for menu in fig.layout.updatemenus or []:
        for b in menu.buttons:
            if len(b.args) > 1:
                ks = {k.split(".", 1)[1] for k in b.args[1] if k.startswith(("xaxis.", "yaxis."))}
                if "xaxis.title.text" in b.args[1] and not CHAVES_EIXO <= ks:
                    erros.append(f"menu '{b.label}' não redefine {CHAVES_EIXO - ks}")
    if p["grafico"] != "mapa_uf":
        tit = (fig.layout.xaxis.title.text if p["grafico"] in ("pontos_ic", "barras_h", "pontos_dim", "halteres", "empilhada_100")
               else fig.layout.yaxis.title.text)
        if not tit:
            erros.append("eixo de valor sem título")
    nomes = [t.name for t in fig.data if t.showlegend is not False and t.name]
    if p["grafico"] in ("barras_agrupadas", "halteres", "linhas_categoria") and len(nomes) < 2:
        erros.append("legenda com menos de 2 séries")
    return erros


def validar_kpis(cfg: dict) -> list[str]:
    erros = []
    k = pd.read_csv(C.AGREG / "K_kpis.csv")
    for item in cfg.get("kpis", []):
        m = item["metrica"]
        sub = k[k["metrica"] == m]
        if sub.empty:
            erros.append(f"KPI {item['id']} ({m}) ausente em K_kpis.csv")
            continue
        r = sub.iloc[0]
        if not r["suprimido"] and pd.isna(r["estimativa"]):
            erros.append(f"KPI {item['id']} ({m}) com estimativa nula sem supressão")
    return erros


def main() -> int:
    cfg = yaml.safe_load(C.DASH_CFG.read_text(encoding="utf-8"))
    T = json.loads(C.TOKENS.read_text(encoding="utf-8"))
    total = 0
    ek = validar_kpis(cfg)
    total += len(ek)
    print(f"KPIs {'OK' if not ek else 'FALHA'}" + "".join(f"\n     - {x}" for x in ek))
    for p in cfg["paineis"]:
        if p["grafico"] == "texto":
            continue
        e = validar_painel(p, T)
        total += len(e)
        print(f"{p['id']:4} {'OK' if not e else 'FALHA'}" + "".join(f"\n     - {x}" for x in e))
    html_txt = (C.DASH_OUT / "cardionexus_dashboard.html").read_text(encoding="utf-8")
    if "A VALIDAR" in html_txt.upper() or "[a validar]" in html_txt:
        print("HTML  FALHA - marcador [a validar] presente"); total += 1
    else:
        print("HTML  OK  - sem marcador [a validar]")
    return total


if __name__ == "__main__":
    raise SystemExit(main())
