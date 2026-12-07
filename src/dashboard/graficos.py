"""Tipos de gráfico do dashboard (dashboard/README.md §4). Cada função: (df, cfg, T) -> go.Figure.

Para criar um tipo novo: escreva a função e registre em TIPOS. Nada mais muda.
Cores vêm de design/tokens.json; mapeamentos de série por entidade em SERIE_COR.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src import config as C

DIM_CHAVE = {"faixa_etaria": "Faixa etária", "sexo": "Sexo", "raca_cor": "Raça/cor", "regiao": "Região",
             "tipo_icp": "Tipo de angioplastia", "condicao": "Condição", "polifarmacia": "Medicamentos no CEAF",
             "polifarmacia_pre": "Polifarmácia prévia (CEAF)"}
ORDEM_NATURAL = {"Faixa etária": C.ORDEM_FAIXA, "faixa_aih": C.ORDEM_FAIXA, "Região": C.ORDEM_REGIAO,
                 "regiao_res": C.ORDEM_REGIAO, "Medicamentos no CEAF": ["Nenhum", "1", "2–4", "5 ou mais"],
                 "Polifarmácia prévia (CEAF)": ["Nenhum", "1", "2–4", "5 ou mais"],
                 "grupo": ["10–20 mg", "40 mg", "80 mg"], "subtipo": ["Angina e infarto", "Isquêmica crônica"],
                 "Horizonte": ["3 meses", "6 meses", "12 meses"]}
ROT_METRICA = {"valor": "Valor faturado da AIH (mediana, R$)", "diarias": "Permanência (mediana, diárias)",
               "uti": "Internações com UTI (%)", "letalidade": "Letalidade (%)",
               "interestadual": "Internação em outra UF (%)",
               "reint_aguda": "Reinternações agudas por 100 pessoas-mês"}
# Nome dos subtipos de CID-10 mostrado ao leitor (as tabelas guardam o código).
NOME_SUBTIPO = {"I20–I24": "Angina e infarto", "I25": "Isquêmica crônica"}


def nomes_legiveis(df: pd.DataFrame) -> pd.DataFrame:
    """Troca códigos de CID-10 por nomes nas colunas de categoria (só para exibição)."""
    df = df.copy()
    for c in ("valor_1", "valor_2"):
        if c in df:
            df[c] = df[c].replace(NOME_SUBTIPO)
    return df


# Rótulo curto dos botões de métrica: cabe na largura do cartão (o eixo dá o nome completo).
ROT_BOTAO = {"valor": "Valor faturado", "diarias": "Permanência", "uti": "Com UTI", "letalidade": "Letalidade",
             "interestadual": "Outra UF", "reint_aguda": "Reinternações"}
LEGENDA = {"Padronizada": "Com a mesma idade e sexo (padronizada)", "Bruta": "Como observado (bruta)",
           "Principal": "Alta até 08/2025", "Sensibilidade": "Alta até 05/2025 (sensibilidade)"}


def _cores(T):
    cat = T["categorical"]["light"]
    ent = T["entidades"]
    seq = T["sequential"]["teal"]
    m = {}
    m.update({k: cat[v - 1] for k, v in ent["regiao"].items()})
    m.update({k: cat[v - 1] for k, v in ent["sexo"].items()})
    m.update({k: cat[v - 1] for k, v in ent["cid"].items()})
    m.update({"I20–I24": cat[ent["cid"]["I20-I24"] - 1]})
    m.update({NOME_SUBTIPO[k]: m[k] for k in NOME_SUBTIPO if k in m})
    m.update({"Clopidogrel": cat[0], "Atorvastatina": cat[2],
              "(1,1) Clopidogrel + Atorvastatina": cat[2], "(1,0) Apenas clopidogrel": cat[0],
              "Padronizada": T["brand"]["navy"], "Bruta": T["text"]["light"]["muted"],
              "Principal": cat[0], "Sensibilidade": T["text"]["light"]["muted"],
              "10–20 mg": seq["400"], "40 mg": seq["600"], "80 mg": seq["800"],
              "Outro município": seq["400"], "Outra UF": seq["700"]})
    return m


def _base(T, cfg, altura=None) -> go.Layout:
    tx = T["text"]["light"]
    sf = T["surface"]["light"]
    ty = T["typography"]
    f_body = ", ".join(ty["family"])
    f_mono = ", ".join(ty["mono_family"])
    return go.Layout(
        height=altura or cfg.get("altura", 360), margin=dict(l=8, r=16, t=48, b=8),
        font=dict(family=f_mono, size=ty["size_px_dashboard"]["mono_label"], color=tx["primary"]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", separators=",.",
        hoverlabel=dict(bgcolor=sf["bg"], bordercolor=sf["border"],
                        font=dict(family=f_body, size=12, color=tx["primary"])),
        legend=dict(orientation="h", y=-0.12, x=0, font=dict(family=f_mono, size=11, color=tx["secondary"])),
        xaxis=dict(gridcolor=sf["grid"], zeroline=False, linecolor=sf["axis_line"],
                   tickfont=dict(family=f_mono, color=tx["muted"], size=11)),
        yaxis=dict(gridcolor=sf["grid"], zeroline=False, linecolor=sf["axis_line"],
                   tickfont=dict(family=f_mono, color=tx["secondary"], size=11)),
    )


def _menu(rotulos: list[str], visiveis: list[list[bool]], T, extras: list[dict] | None = None) -> list[dict]:
    botoes = []
    for i, (r, v) in enumerate(zip(rotulos, visiveis)):
        args = [{"visible": v}]
        if extras:
            args.append(extras[i])
        botoes.append(dict(label=r, method="update", args=args))
    return [dict(type="buttons", direction="right", x=0, y=1.13, xanchor="left", yanchor="bottom",
                 showactive=True, buttons=botoes, pad=dict(r=4, t=0), bgcolor=T["surface"]["light"]["panel"],
                 bordercolor=T["surface"]["light"]["border"],
                 font=dict(family=", ".join(T["typography"]["mono_family"]), size=11, color=T["text"]["light"]["primary"]))]


def _fmt(valor, metrica_ou_unidade: str) -> str:
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return "suprimido (n<10)"
    u = str(metrica_ou_unidade)
    if u.startswith("R$") or u == "valor":
        return "R$ " + f"{valor:,.0f}".replace(",", ".")
    if "diária" in u or u == "diarias":
        return f"{valor:.0f}".replace(".", ",")
    if "100 pessoas" in u:
        return f"{valor:.2f}".replace(".", ",")
    casas = 2 if 0 < abs(valor) < 0.01 else 1
    return f"{100 * valor:.{casas}f}%".replace(".", ",")


def _hover(r: pd.Series) -> str:
    if r["suprimido"]:
        return f"<b>{r['valor_1']}</b><br>suprimido (n<10)"
    u = r["unidade"] if r["tipo"] != "proporcao" else "pct"
    s = f"<b>{r['valor_1']}</b>" + (f" · {r['valor_2']}" if str(r.get("valor_2", "")) not in ("", "nan") else "")
    s += f"<br>{_fmt(r['estimativa'], u if r['tipo'] != 'mediana' else r['unidade'])}"
    if not math.isnan(r["ic_inf"]):
        rot = "P25–P75" if r["tipo"] == "mediana" else "IC 95%"
        s += f"<br>{rot}: {_fmt(r['ic_inf'], u if r['tipo'] != 'mediana' else r['unidade'])} – {_fmt(r['ic_sup'], u if r['tipo'] != 'mediana' else r['unidade'])}"
    if str(r.get("valor_2", "")) == "Padronizada":
        # n/N brutos não reproduzem a taxa padronizada: a dica diz o que a taxa é, sem contagem
        s += "<br>como se a região tivesse a mesma idade e sexo da coorte"
    elif r["tipo"] == "proporcao" and not math.isnan(r["numerador"]):
        s += f"<br>{int(r['numerador']):,} / {int(r['denominador']):,}".replace(",", ".")
    if r["tipo"] == "taxa" and not math.isnan(r.get("n_pacientes", np.nan)):
        s += f"<br>eventos: {int(r['numerador']):,} · pacientes: {int(r['n_pacientes']):,}".replace(",", ".")
    if r["tipo"] == "mediana" and not math.isnan(r["denominador"]):
        s += f"<br>n = {int(r['denominador']):,}".replace(",", ".")
    return s


def _ordenar(cats: list, estrato: str, valores: dict | None = None) -> list:
    nat = ORDEM_NATURAL.get(estrato)
    if nat:
        return [c for c in nat if c in cats] + [c for c in cats if c not in nat]
    fim = [c for c in cats if c == "Sem informação"]
    resto = [c for c in cats if c != "Sem informação"]
    if valores:
        resto.sort(key=lambda c: (np.nan_to_num(valores.get(c, np.nan), nan=-1)), reverse=True)
    return resto + fim


def _eixo_valor(metrica: str, tipo: str, unidade: str, vmax: float = 1.0) -> dict:
    """Atributos completos do eixo de valor. Todos são sempre enviados, para que a troca de
    medida no menu substitua o formato anterior em vez de herdá-lo."""
    base = dict(tickprefix="", ticksuffix="", rangemode="tozero", type="linear")
    if tipo == "proporcao":
        return {**base, "tickformat": _fmt_pct_eixo(vmax)}
    if str(unidade).startswith("R$"):
        return {**base, "tickprefix": "R$ ", "tickformat": ",.0f"}
    if tipo == "taxa":
        return {**base, "tickformat": ".2f"}
    return {**base, "tickformat": ",.0f"}


def _fmt_pct_eixo(vmax: float) -> str:
    return ".1%" if vmax < 0.1 else ".0%"


def _quebra(rot, limite: int = 20) -> str:
    """Quebra rótulos longos de categoria em duas linhas, no espaço mais próximo do meio."""
    rot = str(rot)
    if len(rot) <= limite or " " not in rot:
        return rot
    meio = len(rot) // 2
    esp = min((i for i, ch in enumerate(rot) if ch == " "), key=lambda i: abs(i - meio))
    return rot[:esp] + "<br>" + rot[esp + 1:]


def _rotulo_pct(v: float) -> str:
    txt = f"{100 * v:.2f}".rstrip("0").rstrip(".")
    return txt.replace(".", ",") + "%"


def _ticks_log(vmin: float, vmax: float) -> tuple[list, list]:
    marcas = [m * 10 ** e for e in range(-4, 1) for m in (1, 2, 5) if m * 10 ** e <= 1]
    sel = [m for m in marcas if vmin * 0.6 <= m <= vmax * 1.4]
    return sel, [_rotulo_pct(m) for m in sel]


# ---------------------------------------------------------------- tipos
def linha_ano(df, cfg, T):
    cores = _cores(T)
    fig = go.Figure(layout=_base(T, cfg))
    alpha_2025 = T["special"]["incompleto_2025"]["alpha"]
    for sub, g in df.groupby("valor_2"):
        g = g.sort_values("valor_1")
        c = cores.get(sub, T["categorical"]["light"][0])
        hov = [_hover(r) for _, r in g.iterrows()]
        anos, y = g["valor_1"].tolist(), g["estimativa"].tolist()
        n_sol = len(anos) - 1
        m_cores = ["#FFFFFF"] * max(n_sol - 1, 0) + ([c] if n_sol >= 1 else [])
        m_sizes = [9] * max(n_sol - 1, 0) + ([11] if n_sol >= 1 else [])
        fig.add_scatter(x=anos[:-1], y=y[:-1], mode="lines+markers", name=sub, line=dict(color=c, width=2.5),
                        marker=dict(size=m_sizes, color=m_cores, line=dict(color=c, width=2.5)),
                        hovertext=hov[:-1], hoverinfo="text", legendgroup=sub)
        fig.add_scatter(x=anos[-2:], y=y[-2:], mode="lines+markers", name=sub, showlegend=False,
                        line=dict(color=c, width=2.5, dash="dash"), opacity=alpha_2025,
                        marker=dict(size=9, color="#FFFFFF", line=dict(color=c, width=2.5)),
                        hovertext=hov[-2:], hoverinfo="text", legendgroup=sub)
        fig.add_annotation(x=anos[-1], y=y[-1], text=" " + str(sub).replace(" ", "<br> ", 1), showarrow=False, xanchor="left",
                           font=dict(size=11, color=c))
    anos_all = sorted(df["valor_1"].unique().tolist())
    fig.update_xaxes(tickvals=anos_all, ticktext=[str(a) for a in anos_all[:-1]] + [f"{anos_all[-1]} (parcial)"],
                     range=[min(anos_all) - 0.2, max(anos_all) + 0.6])
    fig.update_yaxes(tickformat=",.0f", rangemode="tozero",
                     title=dict(text=cfg.get("eixo", ""), font=dict(size=11)))
    fig.update_layout(showlegend=False, margin=dict(t=16, r=84))
    return fig


def pontos_ic(df, cfg, T):
    cores = _cores(T)
    fig = go.Figure(layout=_base(T, cfg))
    metricas = cfg.get("filtro_metrica") or [df["metrica"].iloc[0]]
    vis, extras = [], []
    n_traces = []
    for m in metricas:
        d = df[df["metrica"] == m]
        series = [s for s in d["valor_2"].dropna().unique().tolist() if str(s) not in ("", "nan")] or [None]
        e1 = d["estrato_1"].iloc[0]
        base_ser = d[d["valor_2"] == series[0]] if series[0] is not None else d
        cats = _ordenar(d["valor_1"].unique().tolist(), e1, dict(zip(base_ser["valor_1"], base_ser["estimativa"])))
        pos = {c: i for i, c in enumerate(cats)}
        k = 0
        tot_row = d[d["valor_1"] == "Total"]
        iso_val = float(tot_row["estimativa"].iloc[0]) if not tot_row.empty and not tot_row["suprimido"].iloc[0] else None
        r0 = d.iloc[0]
        # Taxas: eixo ajustado à faixa dos IC (marca de posição, não de comprimento), para os pontos
        # não ficarem espremidos num canto do painel. Proporções e medianas seguem a partir de zero.
        faixa = None
        if r0["tipo"] == "taxa" and d["ic_inf"].notna().any():
            lo, hi = float(d["ic_inf"].min()), float(d["ic_sup"].max())
            pad = max((hi - lo) * 0.18, 1e-6)
            faixa = [max(0.0, lo - pad), hi + pad]
        x_sup = faixa[0] if faixa else 0
        for j, s in enumerate(series):
            g = d if s is None else d[d["valor_2"] == s]
            off = (j - (len(series) - 1) / 2) * (0.3 if len(series) > 1 else 0)
            y = [pos[c] + off for c in g["valor_1"]]
            est = g["estimativa"].to_numpy(float)
            vazado = s in ("Bruta", "Sensibilidade")
            if vazado:
                cor = T["special"]["contexto"]["no"]
            elif "letalidade" in str(m):
                cor = T["roles"]["paciente"]["color"]
            else:
                cor = cores.get(s, T["categorical"]["light"][2]) if s else T["categorical"]["light"][2]
            hov_txt = []
            for _, r in g.iterrows():
                ht = _hover(r)
                if iso_val is not None and not r["suprimido"] and r["tipo"] == "proporcao" and r["valor_1"] != "Total":
                    delta_pp = (float(r["estimativa"]) - iso_val) * 100
                    sinal = "+" if delta_pp >= 0 else ""
                    ht += f"<br>diferença para o total: {sinal}{delta_pp:.2f} p.p.".replace(".", ",")
                hov_txt.append(ht)
            fig.add_scatter(
                x=est, y=y, mode="markers", name=LEGENDA.get(s, str(s)) if s else ROT_METRICA.get(m, m),
                showlegend=bool(s) and m == metricas[0],
                marker=dict(size=9 if vazado else 11, color="#FFFFFF" if vazado else cor, line=dict(color=cor, width=2.5)),
                error_x=dict(type="data", symmetric=False, array=(g["ic_sup"] - g["estimativa"]).to_numpy(float),
                             arrayminus=(g["estimativa"] - g["ic_inf"]).to_numpy(float), color=cor, thickness=2 if vazado else 2.5, width=0),
                hovertext=hov_txt, hoverinfo="text", visible=(m == metricas[0]))
            k += 1
            sup = g[g["suprimido"]]
            if len(sup):
                fig.add_scatter(x=[x_sup] * len(sup), y=[pos[c] + off for c in sup["valor_1"]], mode="text", text=["n<10"] * len(sup),
                                textposition="middle right", textfont=dict(size=10, color=T["text"]["light"]["muted"]),
                                showlegend=False, hoverinfo="skip", visible=(m == metricas[0]))
                k += 1
        n_traces.append(k)
        faixa_attr = {"xaxis.range": faixa, "xaxis.autorange": False} if faixa else {"xaxis.autorange": True}
        extras.append({"yaxis.tickvals": list(pos.values()), "yaxis.ticktext": [_quebra(c) for c in cats],
                       "yaxis.range": [len(cats) - 0.45, -0.55],
                       **{f"xaxis.{a}": b for a, b in _eixo_valor(m, r0["tipo"], r0["unidade"], float(d["ic_sup"].max())).items()},
                       **faixa_attr,
                       "xaxis.title.text": cfg.get("eixo") or ROT_METRICA.get(m, "")})
    total = sum(n_traces)
    ini = 0
    for k in n_traces:
        vis.append([ini <= i < ini + k for i in range(total)])
        ini += k
    e0 = extras[0]
    fig.update_yaxes(tickvals=e0["yaxis.tickvals"], ticktext=e0["yaxis.ticktext"], range=e0["yaxis.range"],
                     showgrid=True, gridcolor=T["surface"]["light"]["grid"], griddash="dot", automargin=True)
    fig.update_xaxes(**{a.split(".", 1)[1]: b for a, b in e0.items() if a.startswith("xaxis.") and a != "xaxis.title.text"},
                     title=dict(text=e0["xaxis.title.text"], font=dict(size=11)), automargin=True)
    if len(metricas) > 1:
        fig.update_layout(updatemenus=_menu([ROT_BOTAO.get(m, ROT_METRICA.get(m, m).split(" (")[0]) for m in metricas], vis, T, extras))
    else:
        fig.update_layout(margin=dict(t=36), legend=dict(y=1.02, yanchor="bottom", x=0, xanchor="left"))
    return fig


def barras_h(df, cfg, T):
    fig = go.Figure(layout=_base(T, cfg))
    if cfg.get("metrica"):
        df = df[df["metrica"] == cfg["metrica"]]
    dims = [DIM_CHAVE.get(x, x) for x in (cfg.get("filtro_dimensao") or [df["estrato_1"].iloc[0]])]
    total = df[df["estrato_1"] == "Total"]
    cor = T["sequential"]["teal"]["500"]
    vis, extras, n_tr = [], [], []
    xmax = float(np.nanmax(df["ic_sup"].to_numpy(float))) if df["ic_sup"].notna().any() else 1.0
    for dim in dims:
        d = df[df["estrato_1"] == dim]
        cats = _ordenar(d["valor_1"].tolist(), dim, dict(zip(d["valor_1"], d["estimativa"])))
        d = d.set_index("valor_1").loc[cats].reset_index()
        cores = [T["special"]["sem_informacao"] if c == "Sem informação" else cor for c in cats]
        fig.add_bar(x=d["estimativa"], y=cats, orientation="h", marker=dict(color=cores, cornerradius=T["layout"]["corner_radius_px"]),
                    error_x=dict(type="data", symmetric=False, array=(d["ic_sup"] - d["estimativa"]),
                                 arrayminus=(d["estimativa"] - d["ic_inf"]), color=T["text"]["light"]["secondary"], thickness=1.2, width=0),
                    hovertext=[_hover(r) for _, r in d.iterrows()], hoverinfo="text", showlegend=False,
                    text=[_fmt(v, "pct") if not math.isnan(v) else "" for v in d["estimativa"]], textposition="outside",
                    cliponaxis=False, textfont=dict(size=11, color=T["text"]["light"]["secondary"]), visible=(dim == dims[0]))
        sup = d[d["suprimido"]]
        fig.add_bar(x=[xmax * 0.04] * len(sup), y=sup["valor_1"], orientation="h", showlegend=False,
                    marker=dict(color="#FFFFFF", line=dict(color=T["special"]["suprimido"]["edge"], width=1),
                                pattern=dict(shape="/", fgcolor=T["special"]["suprimido"]["edge"], size=5)),
                    text=["n<10"] * len(sup), textposition="outside", hoverinfo="skip", visible=(dim == dims[0]))
        n_tr.append(2)
        extras.append({"yaxis.categoryarray": cats})
    tot = sum(n_tr)
    vis = [[j // 2 == i for j in range(tot)] for i in range(len(dims))]
    fig.update_yaxes(categoryorder="array", categoryarray=extras[0]["yaxis.categoryarray"], autorange="reversed", showgrid=False)
    fig.update_xaxes(tickformat=_fmt_pct_eixo(xmax), range=[0, xmax * 1.18], title=dict(text=cfg.get("eixo", ""), font=dict(size=11)))
    if len(total):
        t = total.iloc[0]
        if not t["suprimido"]:
            fig.add_vline(x=t["estimativa"], line=dict(color=T["brand"]["crimson"], width=1.5, dash="dot"),
                          annotation_text=f"Total {_fmt(t['estimativa'], 'pct')}", annotation_position="top",
                          annotation_font=dict(size=11, color=T["brand"]["crimson"]))
    if len(dims) > 1:
        fig.update_layout(updatemenus=_menu(dims, vis, T, extras))
    else:
        fig.update_layout(margin=dict(t=16))
    fig.update_layout(bargap=0.35)
    return fig


def barras_agrupadas(df, cfg, T):
    cores = _cores(T)
    fig = go.Figure(layout=_base(T, cfg))
    log = cfg.get("escala") == "log"
    padrao = [e for e in df["estrato_1"].unique().tolist() if e != "Total"][:1]
    dims = [DIM_CHAVE.get(x, x) for x in (cfg.get("filtro_dimensao") or padrao)]
    series = [s for s in df["valor_2"].unique().tolist() if str(s) not in ("", "nan")]
    vis_por_dim, extras = [], []
    total = df[df["estrato_1"] == "Total"]
    for dim in dims:
        d = pd.concat([total.assign(valor_1="Total"), df[df["estrato_1"] == dim]]) if len(total) else df[df["estrato_1"] == dim]
        cats = _ordenar([c for c in d["valor_1"].unique().tolist() if c != "Total"], dim)
        cats = (["Total"] if len(total) else []) + cats
        idx = []
        for s in series:
            g = d[d["valor_2"] == s].set_index("valor_1").reindex(cats).reset_index()
            rot = dict(text=[_fmt(v, "pct") if not pd.isna(v) else "" for v in g["estimativa"]],
                       textposition="inside", insidetextanchor="end", textangle=0,
                       textfont=dict(size=10, color="#FFFFFF")) if log else {}
            fig.add_bar(x=g["valor_1"], y=g["estimativa"], name=s, marker=dict(color=cores.get(s), cornerradius=T["layout"]["corner_radius_px"]), **rot,
                        error_y=dict(type="data", symmetric=False, array=(g["ic_sup"] - g["estimativa"]),
                                     arrayminus=(g["estimativa"] - g["ic_inf"]), color=T["text"]["light"]["secondary"], thickness=1.2, width=0),
                        hovertext=[_hover(r) if isinstance(r["valor_1"], str) and not pd.isna(r.get("tipo")) else "" for _, r in g.iterrows()],
                        hoverinfo="text", visible=(dim == dims[0]), legendgroup=s, showlegend=(dim == dims[0]))
            idx.append(len(fig.data) - 1)
        sup_cats = [c for c in cats if (d[(d["valor_1"] == c)]["suprimido"]).any()]
        if sup_cats:
            pos_ic = df["ic_inf"].to_numpy(float)
            y_sup = float(np.nanmin(pos_ic[pos_ic > 0])) * 0.7 if log else 0
            fig.add_scatter(x=sup_cats, y=[y_sup] * len(sup_cats), mode="text", text=["n<10"] * len(sup_cats),
                            textposition="top center", textfont=dict(size=11, color=T["text"]["light"]["muted"]),
                            hovertext=["suprimido (n<10) em ao menos uma série"] * len(sup_cats), hoverinfo="text",
                            showlegend=False, visible=(dim == dims[0]))
            idx.append(len(fig.data) - 1)
        vis_por_dim.append(idx)
        extras.append({"xaxis.categoryarray": cats})
    tot = len(fig.data)
    vis = [[i in idx for i in range(tot)] for idx in vis_por_dim]
    fig.update_xaxes(categoryorder="array", categoryarray=extras[0]["xaxis.categoryarray"], showgrid=False)
    titulo_eixo = cfg.get("eixo", "") + (" · escala log" if log else "")
    if log:
        v = df.loc[~df["suprimido"], ["ic_inf", "estimativa", "ic_sup"]].to_numpy(float)
        vmin, vmax = float(np.nanmin(v[v > 0])), float(np.nanmax(v))
        tv, tt = _ticks_log(vmin, vmax)
        fig.update_yaxes(type="log", range=[math.log10(vmin * 0.6), math.log10(vmax * 1.25)], tickvals=tv, ticktext=tt)
    else:
        fig.update_yaxes(tickformat=_fmt_pct_eixo(float(df["ic_sup"].max())), rangemode="tozero")
    fig.update_yaxes(title=dict(text=titulo_eixo, font=dict(size=11)))
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08, legend=dict(y=1.02, yanchor="bottom", x=0, xanchor="left"))
    if len(dims) > 1:
        fig.update_layout(updatemenus=_menu(dims, vis, T, extras), legend=dict(y=1.0, x=1, xanchor="right"))
    else:
        fig.update_layout(margin=dict(t=36))
    return fig


_GEO = None
# rótulos deslocados para fora do mapa nas UF pequenas do litoral (lon, lat)
# Litoral do Nordeste: coluna única à direita, espaçamento vertical fixo de 2°, para não sobrepor.
ROTULO_FORA = {"RN": (-32.6, -4.4), "PB": (-32.6, -6.4), "PE": (-32.6, -8.4), "AL": (-32.6, -10.4),
               "SE": (-32.6, -12.4), "ES": (-37.4, -20.2), "RJ": (-40.6, -24.4), "DF": (-46.2, -15.3)}


def _fmt_mapa(v: float, un: str) -> str:
    """Valor curto para rótulo no mapa (o valor completo fica na dica)."""
    if str(un).startswith("R$"):
        return (f"{v / 1000:.1f}".replace(".", ",") + " mil") if v >= 1000 else f"{v:.0f}"
    return _fmt(v, un)


def _geo():
    global _GEO
    if _GEO is None:
        import json as _json
        _GEO = _json.loads((C.RAIZ / "design" / "geo" / "br_uf.json").read_text(encoding="utf-8"))
    return _GEO


def mapa_uf(df, cfg, T):
    """Coroplético das UF (malha IBGE, sem mapa-base externo). UF suprimida em cinza claro, rotulada n<10."""
    geo = _geo()
    pos = {f["id"]: f["properties"]["rotulo"] for f in geo["features"]}
    fig = go.Figure(layout=_base(T, cfg))
    metricas = cfg.get("filtro_metrica") or [df["metrica"].iloc[0]]
    tx = T["text"]["light"]
    n_por = []
    for i, m in enumerate(metricas):
        seq = T["sequential"]["crimson"] if m == "letalidade" else T["sequential"]["teal"]
        escala = [[0, seq["100"]], [0.5, seq["400"]], [1, seq["800"]]]
        d = df[df["metrica"] == m].set_index("valor_1")
        ok = d[~d["suprimido"]]
        if ok.empty:
            continue
        ufs = [u for u in pos if u in ok.index]
        sup = [u for u in pos if u not in ok.index]
        vals = np.array([ok.loc[u, "estimativa"] for u in ufs], float)
        un = ok["unidade"].iloc[0] if ok["tipo"].iloc[0] == "mediana" else "pct"
        cvals = vals
        cbar_ticks = dict(tickformat=_fmt_pct_eixo(np.nanmax(vals)) if un == "pct" else ",.0f",
                          tickprefix="R$ " if un != "pct" else "")
        rot_cbar = "Valor faturado<br>mediano (R$)" if un != "pct" else ROT_METRICA.get(m, m).split(" (")[0]
        hov = []
        for u in ufs:
            r = ok.loc[u].copy(); r["valor_1"] = u
            hov.append(_hover(r))
        vis0 = i == 0
        fig.add_choropleth(geojson=geo, locations=ufs, z=cvals, featureidkey="id", colorscale=escala,
                           zmin=np.nanmin(cvals), zmax=np.nanmax(cvals), marker=dict(line=dict(color="#FFFFFF", width=0.8)),
                           colorbar=dict(title=dict(text=rot_cbar, font=dict(size=10), side="top"), thickness=10, len=0.4,
                                         x=0.02, xanchor="left", y=0.04, yanchor="bottom", **cbar_ticks),
                           hovertext=hov, hoverinfo="text", showlegend=False, visible=vis0, name=m)
        fig.add_choropleth(geojson=geo, locations=sup, z=[0] * len(sup), featureidkey="id",
                           colorscale=[[0, "#EEF1F4"], [1, "#EEF1F4"]],
                           showscale=False, marker=dict(line=dict(color=T["special"]["suprimido"]["edge"], width=0.6)),
                           hovertext=[f"<b>{u}</b><br>suprimido (n<10)" for u in sup], hoverinfo="text",
                           showlegend=False, visible=vis0, name="suprimido")
        # rótulos: UF + valor (ou n<10); UF pequenas com rótulo fora e linha-guia
        todos = ufs + sup
        # UF no interior: duas linhas (sigla / valor), mais estreitas que o estado; litoral: uma linha.
        sep = lambda u: " " if u in ROTULO_FORA else "<br>"
        textos = ([f"<b>{u}</b>{sep(u)}{_fmt_mapa(v, un)}" for u, v in zip(ufs, vals)]
                  + [f"<b>{u}</b>{sep(u)}n<10" for u in sup])
        lim = np.nanmin(cvals) + 0.6 * (np.nanmax(cvals) - np.nanmin(cvals))
        escuro = {u for u, c in zip(ufs, cvals) if c > lim and u not in ROTULO_FORA}
        cores_txt = ["#FFFFFF" if u in escuro else tx["primary"] for u in todos]
        lon = [ROTULO_FORA.get(u, pos[u])[0] for u in todos]
        lat = [ROTULO_FORA.get(u, pos[u])[1] for u in todos]
        fig.add_scattergeo(lon=lon, lat=lat, text=textos, mode="text", textfont=dict(size=9, color=cores_txt, shadow="auto"),
                           hoverinfo="skip", showlegend=False, visible=vis0,
                           textposition=["middle right" if u in ROTULO_FORA else "middle center" for u in todos])
        guias_lon, guias_lat = [], []
        for u in todos:
            if u in ROTULO_FORA:
                guias_lon += [pos[u][0], ROTULO_FORA[u][0], None]
                guias_lat += [pos[u][1], ROTULO_FORA[u][1], None]
        fig.add_scattergeo(lon=guias_lon, lat=guias_lat, mode="lines", line=dict(width=0.6, color=tx["muted"]),
                           hoverinfo="skip", showlegend=False, visible=vis0)
        # ponto invisível a leste: reserva espaço para os rótulos externos do litoral
        fig.add_scattergeo(lon=[-20.5], lat=[-8], mode="markers", marker=dict(size=1, opacity=0),
                           hoverinfo="skip", showlegend=False, visible=vis0)
        n_por.append(5)
    fig.update_geos(visible=False, fitbounds=False, projection_type="mercator", center=dict(lon=-48.5, lat=-14.5),
                    lonaxis_range=[-74.5, -22.5], lataxis_range=[-34.5, 6], bgcolor="rgba(0,0,0,0)")
    fig.update_layout(margin=dict(l=0, r=0, t=40, b=0), dragmode=False)
    tot = sum(n_por)
    vis = [[j // 5 == i for j in range(tot)] for i in range(len(metricas))]
    if len(metricas) > 1:
        fig.update_layout(updatemenus=_menu([ROT_BOTAO.get(m, ROT_METRICA.get(m, m).split(" (")[0]) for m in metricas], vis, T))
    return fig


def funil_jornada(df: pd.DataFrame, p: dict, T: dict) -> go.Figure:
    """Funil da Jornada Única: conecta K_kpis.csv (coorte/AIH/ICP) e H8_persistencia.csv (3m/12m)."""
    b = T["brand"]
    k = df.set_index("metrica")
    h8 = pd.read_csv(C.AGREG / "H8_persistencia.csv")
    h8_tot = h8[(h8["metrica"] == "persistencia_clop") & (h8["valor_2"] == "Total")].set_index("valor_1")

    n_pac = int(k.loc["n_pacientes", "estimativa"])
    n_aih = int(k.loc["n_aih", "estimativa"])
    n_icp = int(k.loc["prop_icp", "numerador"])
    p_icp = float(k.loc["prop_icp", "estimativa"])
    n_sob = int(h8_tot.loc["3 meses", "denominador"])
    n_3m = int(h8_tot.loc["3 meses", "numerador"])
    p_3m = float(h8_tot.loc["3 meses", "estimativa"])
    n_12m = int(h8_tot.loc["12 meses", "numerador"])
    p_12m = float(h8_tot.loc["12 meses", "estimativa"])

    def pct(n, v):
        return f"{n:,} ({v*100:.1f}%)".replace(",", "X").replace(".", ",").replace("X", ".")

    def milhar(n):
        return f"{n:,}".replace(",", ".")

    # Internações: rosca (parte de um todo). Pessoas: funil que se estreita a cada etapa.
    if p.get("etapas") == "internacoes":
        n_sem = n_aih - n_icp
        fig = go.Figure(go.Pie(
            labels=["Com angioplastia", "Sem angioplastia"], values=[n_icp, n_sem], hole=0.62, sort=False,
            direction="clockwise", rotation=0, marker=dict(colors=[b["teal"], T["sequential"]["teal"]["100"]],
                                                           line=dict(color="#FFFFFF", width=2)),
            text=[pct(n_icp, p_icp), pct(n_sem, 1 - p_icp)], textinfo="label+text", textposition="outside",
            textfont=dict(size=11, color=T["text"]["light"]["primary"]),
            hovertemplate="<b>%{label}</b><br>%{text} das internações<extra></extra>", showlegend=False))
        fig.update_layout(_base(T, p))
        fig.update_layout(margin=dict(l=16, r=16, t=24, b=24), xaxis=dict(visible=False), yaxis=dict(visible=False),
                          annotations=[dict(text=f"<b>{milhar(n_aih)}</b><br>internações", x=0.5, y=0.5, showarrow=False,
                                            font=dict(size=14, color=b["navy"]))])
        return fig

    etapas = [
        ("1. Pessoas na coorte", n_pac, milhar(n_pac), b["navy"]),
        ("2. Vivas após a 1ª angioplastia", n_sob, milhar(n_sob), b["teal"]),
        ("3. Clopidogrel no CEAF em 3 meses", n_3m, pct(n_3m, p_3m), b["crimson"]),
        ("4. Clopidogrel no CEAF em 12 meses", n_12m, pct(n_12m, p_12m), b["crimson"]),
    ]
    fig = go.Figure(go.Funnel(
        y=[e[0] for e in etapas], x=[e[1] for e in etapas],
        marker=dict(color=[e[3] for e in etapas], line=dict(width=0)),
        connector=dict(fillcolor=T["surface"]["light"]["grid"], line=dict(color=T["surface"]["light"]["border"], width=1)),
        text=[e[2] for e in etapas], textinfo="text", textposition=["inside", "inside", "outside", "outside"], cliponaxis=False,
        textfont=dict(size=11, color=T["text"]["light"]["primary"]), insidetextfont=dict(size=12, color="#FFFFFF"),
        hovertemplate="%{y}<br><b>%{text}</b><extra></extra>", showlegend=False))
    fig.update_layout(_base(T, p))
    fig.update_layout(
        xaxis=dict(visible=False, title=dict(text=p.get("eixo", "Pessoas"))),
        yaxis=dict(title="", showgrid=False),
        margin=dict(l=10, r=10, t=12, b=12),
    )
    return fig


def linha_horizonte(df: pd.DataFrame, p: dict, T: dict) -> go.Figure:
    """Evolução temporal por horizonte (3m -> 6m -> 12m) com linhas por região e Total."""
    horizontes = ["3 meses", "6 meses", "12 meses"]
    sub = df[df["metrica"] == p.get("metrica", "persistencia_clop")].copy()
    sub["valor_1"] = pd.Categorical(sub["valor_1"], categories=horizontes, ordered=True)
    sub = sub.sort_values("valor_1")

    cores = _cores(T)
    cores["Total"] = T["brand"]["navy"]
    cores["Sudeste"] = "#1D4ED8"
    cores["Sul"] = T["brand"]["teal"]
    cores["Nordeste"] = "#D97706"

    ordem_series = ["Sudeste", "Sul", "Total", "Nordeste"]
    fig = go.Figure()
    suprimidas = []
    finais: list[tuple[float, str, str]] = []

    for serie in ordem_series:
        g = sub[sub["valor_2"] == serie]
        if g.empty or g["suprimido"].all():
            if not g.empty:
                suprimidas.append(serie)
            continue
        g_ok = g[~g["suprimido"]]
        is_total = serie == "Total"
        cor = cores.get(serie, T["brand"]["teal"])
        textos = [f"{v * 100:.1f}%".replace(".", ",") for v in g_ok["estimativa"]]
        # O último marco recebe rótulo à direita, afastado dos vizinhos (ver abaixo), para não sobrepor.
        x_ok = g_ok["valor_1"].astype(str).tolist()
        for i, (x, v) in enumerate(zip(x_ok, g_ok["estimativa"])):
            if x == horizontes[-1]:
                finais.append((float(v), textos[i], cor))
                textos[i] = ""
        fig.add_trace(go.Scatter(
            x=g_ok["valor_1"].astype(str),
            y=g_ok["estimativa"],
            mode="lines+markers+text",
            name=serie,
            line=dict(color=cor, width=2.5 if is_total else 2.2, dash="dot" if is_total else "solid"),
            marker=dict(size=8, color=cor),
            error_y=dict(
                type="data",
                symmetric=False,
                array=(g_ok["ic_sup"] - g_ok["estimativa"]).tolist(),
                arrayminus=(g_ok["estimativa"] - g_ok["ic_inf"]).tolist(),
                color=cor,
                thickness=1.2,
                width=4,
            ),
            text=textos,
            textposition="top center",
            textfont=dict(size=11, color=cor),
            hovertext=[_hover(r) for _, r in g_ok.iterrows()],
            hovertemplate="%{hovertext}<extra></extra>",
        ))

    if sub["suprimido"].any():
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="markers",
            name="Norte e Centro-Oeste: suprimido (n<10)",
            marker=dict(size=0, color="rgba(0,0,0,0)"),
            hovertext=["n<10"],
            showlegend=True,
        ))

    # Rótulos do último marco: ordenados por valor e afastados no mínimo `folga` no eixo y.
    folga, ultimo = 0.026, None
    for v, txt, cor in sorted(finais):
        y = v if ultimo is None else max(v, ultimo + folga)
        ultimo = y
        fig.add_annotation(x=horizontes[-1], y=y, text=txt, showarrow=False, xanchor="left", xshift=12,
                           font=dict(size=11, color=cor))

    fig.update_layout(_base(T, p))
    fig.update_layout(
        xaxis=dict(title="", categoryorder="array", categoryarray=horizontes, range=[-0.25, 2.5]),
        yaxis=dict(title=dict(text=p.get("eixo", "% com APAC de clopidogrel")),
                   tickformat=".0%", range=[0, 0.36]),
        margin=dict(l=16, r=24, t=28, b=48),
    )
    return fig


def _ic_x(g: pd.DataFrame) -> dict:
    return dict(type="data", symmetric=False, array=(g["ic_sup"] - g["estimativa"]).to_numpy(float),
                arrayminus=(g["estimativa"] - g["ic_inf"]).to_numpy(float), width=0, thickness=2)


def _dims(df: pd.DataFrame, cfg: dict) -> list[str]:
    padrao = [e for e in df["estrato_1"].unique().tolist() if e != "Total"][:1]
    return [DIM_CHAVE.get(x, x) for x in (cfg.get("filtro_dimensao") or padrao)]


def _vis(grupos: list[list[int]], tot: int) -> list[list[bool]]:
    return [[i in g for i in range(tot)] for g in grupos]


def outros_fatores(df, cfg, T) -> list[tuple[str, go.Figure]]:
    """Painéis menores, um por fator de `outros_fatores`, na mesma escala do painel principal."""
    figs = []
    for x in cfg.get("outros_fatores", []):
        dim = DIM_CHAVE.get(x, x)
        n = int((df[(df["metrica"] == cfg.get("metrica", df["metrica"].iloc[0]))]["estrato_1"] == dim).sum()) + 1
        sub = {**cfg, "filtro_dimensao": [x], "mapa_regiao": False, "altura": 70 + 30 * n}
        f = pontos_dim(df, sub, T)
        f.update_layout(margin=dict(t=22 if f.layout.annotations else 8, b=8, l=8, r=48))
        f.update_xaxes(title=dict(text=""))
        figs.append((dim, f))
    return figs


def pontos_dim(df, cfg, T):
    """Pontos com IC, um corte por botão; o Total abre cada corte. Com `mapa_regiao: true`, o corte
    Região vira mapas lado a lado, um por região com dado (regiões suprimidas só são citadas em nota)."""
    if cfg.get("metrica"):
        df = df[df["metrica"] == cfg["metrica"]]
    fig = go.Figure(layout=_base(T, cfg))
    tx = T["text"]["light"]
    seq = T["sequential"]["crimson"] if cfg.get("cor_ponto") == "crimson" else T["sequential"]["teal"]
    cor = seq["600"]
    dims = _dims(df, cfg)
    total = df[df["estrato_1"] == "Total"]
    xmax = float(np.nanmax(df["ic_sup"].to_numpy(float)))
    eixo = _eixo_valor(cfg.get("metrica", ""), "proporcao", "pct", xmax)
    grupos, extras, rotulos = [], [], []
    for dim in dims:
        d = df[df["estrato_1"] == dim]
        if dim == "Região" and cfg.get("mapa_regiao"):
            # Só regiões com dado: cada uma em seu próprio mapa, lado a lado, da maior para a menor proporção.
            ok = d[~d["suprimido"]].set_index("valor_1")
            regs = ok["estimativa"].sort_values(ascending=False).index.tolist()
            sup_regs = [r for r in C.ORDEM_REGIAO if r in d["valor_1"].tolist() and r not in regs]
            zmin, zmax = float(ok["estimativa"].min()) - 0.15, float(ok["estimativa"].max())
            i0 = len(fig.data)
            larg = 1 / len(regs)
            anots = []
            for k, r in enumerate(regs):
                geo_id = "geo" if k == 0 else f"geo{k + 1}"
                ufs = [u for u, rr in C.UF_REGIAO.items() if rr == r]
                linha_r = {**ok.loc[r].to_dict(), "valor_1": r}
                fig.add_choropleth(geojson=_geo(), locations=ufs, z=[float(ok.loc[r, "estimativa"])] * len(ufs),
                                   featureidkey="id", name="regiao", geo=geo_id, colorscale=[[0, seq["200"]], [1, seq["800"]]],
                                   zmin=zmin, zmax=zmax, marker=dict(line=dict(color="#FFFFFF", width=0.8)), showscale=False,
                                   hovertext=[_hover(linha_r)] * len(ufs), hoverinfo="text", visible=not grupos)
                fig.layout[geo_id] = dict(domain=dict(x=[k * larg + 0.02, (k + 1) * larg - 0.02], y=[0.2, 1]),
                                          visible=False, fitbounds="locations", projection_type="mercator",
                                          bgcolor="rgba(0,0,0,0)")
                anots.append(dict(x=(k + 0.5) * larg, y=0.13, xref="paper", yref="paper", showarrow=False,
                                  text=f"<b>{_fmt(ok.loc[r, 'estimativa'], 'pct')}</b>",
                                  font=dict(size=26, color=seq["800"])))
                anots.append(dict(x=(k + 0.5) * larg, y=0.03, xref="paper", yref="paper", showarrow=False,
                                  text=r, font=dict(size=13, color=tx["primary"])))
            if sup_regs:
                anots.append(dict(x=0, y=1.0, xref="paper", yref="paper", xanchor="left", yanchor="bottom", showarrow=False,
                                  text=f"{' e '.join(sup_regs)}: menos de 10 pessoas (n<10), não mostrado",
                                  font=dict(size=10, color=tx["muted"])))
            grupos.append(list(range(i0, len(fig.data))))
            extras.append({"xaxis.visible": False, "yaxis.visible": False, "annotations": anots})
            rotulos.append(dim)
            continue
        # Categorias suprimidas (n<10) não viram linha vazia: são citadas numa nota acima do gráfico.
        sup_nomes = d.loc[d["suprimido"], "valor_1"].tolist()
        d = d[~d["suprimido"]]
        cats = _ordenar(d["valor_1"].tolist(), dim, dict(zip(d["valor_1"], d["estimativa"])))
        d = pd.concat([total, d.set_index("valor_1").loc[cats].reset_index()])
        cats = ["Total"] + cats
        ok = d[~d["suprimido"]]
        nota = ([dict(x=0, y=1.0, xref="paper", yref="paper", xanchor="left", yanchor="bottom", showarrow=False,
                      text=f"n<10, não mostrado: {', '.join(sup_nomes)}", font=dict(size=10, color=tx["muted"]))]
                if sup_nomes else [])
        cores = [T["brand"]["navy"] if c == "Total" else (T["special"]["sem_informacao"] if c == "Sem informação" else cor)
                 for c in ok["valor_1"]]
        i0 = len(fig.data)
        fig.add_scatter(x=ok["estimativa"].to_numpy(float), y=ok["valor_1"], mode="markers", showlegend=False,
                        marker=dict(size=12, color=cores, line=dict(color="#FFFFFF", width=1)),
                        error_x={**_ic_x(ok), "color": tx["secondary"]},
                        hovertext=[_hover(r) for _, r in ok.iterrows()], hoverinfo="text", visible=not grupos)
        fig.add_scatter(x=ok["ic_sup"].to_numpy(float), y=ok["valor_1"], mode="text",
                        text=["  " + _fmt(v, "pct") for v in ok["estimativa"]], textposition="middle right",
                        textfont=dict(size=11, color=tx["secondary"]), hoverinfo="skip", showlegend=False,
                        cliponaxis=False, visible=not grupos)
        grupos.append(list(range(i0, len(fig.data))))
        extras.append({"xaxis.visible": True, "yaxis.visible": True, "yaxis.categoryarray": cats, "annotations": nota,
                       **{f"xaxis.{a}": b for a, b in eixo.items()}, "xaxis.range": [0, min(1.0, xmax * 1.12)],
                       "xaxis.title.text": cfg.get("eixo", "")})
        rotulos.append(dim)
    e0 = extras[0]
    fig.update_layout(annotations=e0.get("annotations", []))
    prim = next((e for e in extras if "yaxis.categoryarray" in e), None)
    if prim:
        fig.update_yaxes(type="category", categoryorder="array", categoryarray=prim["yaxis.categoryarray"],
                         autorange="reversed", showgrid=True, griddash="dot", visible=e0.get("yaxis.visible", True), automargin=True)
        fig.update_xaxes(**{k.split(".", 1)[1]: v for k, v in prim.items() if k.startswith("xaxis.") and k.count(".") == 1 and k != "xaxis.visible"},
                         title=dict(text=cfg.get("eixo", ""), font=dict(size=11)), visible=e0.get("xaxis.visible", True))
    else:  # só mapas
        fig.update_xaxes(visible=False, title=dict(text=cfg.get("eixo", "")))
        fig.update_yaxes(visible=False)
        fig.update_layout(margin=dict(t=28))
    fig.update_layout(dragmode=False)
    if len(rotulos) == 1 and prim:
        fig.update_layout(margin=dict(t=26 if e0.get("annotations") else 12))
    if len(rotulos) > 1:
        fig.update_layout(updatemenus=_menu(rotulos, _vis(grupos, len(fig.data)), T, extras))
    return fig


def halteres(df, cfg, T):
    """Halteres: dois pontos por categoria (uma cor por série) ligados por uma linha; a distância é o achado."""
    cores = _cores(T)
    tx = T["text"]["light"]
    fig = go.Figure(layout=_base(T, cfg))
    dims = _dims(df, cfg)
    series = [s for s in df["valor_2"].unique().tolist() if str(s) not in ("", "nan")]
    total = df[df["estrato_1"] == "Total"]
    xmax = float(np.nanmax(df["ic_sup"].to_numpy(float)))
    eixo = _eixo_valor("", "proporcao", "pct", xmax)
    grupos, extras = [], []
    for dim in dims:
        d = df[df["estrato_1"] == dim]
        cats = (["Total"] if len(total) else []) + _ordenar(d["valor_1"].unique().tolist(), dim)
        d = pd.concat([total, d])
        ok = d[~d["suprimido"]]
        i0 = len(fig.data)
        lx, ly = [], []
        for c in cats:
            v = ok[ok["valor_1"] == c]["estimativa"].to_numpy(float)
            if len(v) >= 2:
                lx += [v.min(), v.max(), None]
                ly += [c, c, None]
        fig.add_scatter(x=lx, y=ly, mode="lines", line=dict(color=T["surface"]["light"]["border"], width=4),
                        hoverinfo="skip", showlegend=False, visible=not grupos)
        for s in series:
            g = ok[ok["valor_2"] == s]
            c_s = cores.get(s, T["categorical"]["light"][0])
            fig.add_scatter(x=g["estimativa"].to_numpy(float), y=g["valor_1"], mode="markers", name=s,
                            legendgroup=s, showlegend=not grupos,
                            marker=dict(size=12, color=c_s, line=dict(color="#FFFFFF", width=1)),
                            error_x={**_ic_x(g), "color": c_s},
                            hovertext=[_hover(r) for _, r in g.iterrows()], hoverinfo="text", visible=not grupos)
            # rótulo: abaixo do menor valor e acima do maior, para não se sobreporem quando estão perto
            menor = {c: float(ok[ok["valor_1"] == c]["estimativa"].min()) for c in g["valor_1"]}
            baixo = [len(ok[ok["valor_1"] == c]) >= 2 and v <= menor[c] for c, v in zip(g["valor_1"], g["estimativa"])]
            fig.add_scatter(x=g["estimativa"].to_numpy(float), y=g["valor_1"],
                            mode="markers+text", marker=dict(size=26, opacity=0), text=[_fmt(v, "pct") for v in g["estimativa"]],
                            textposition=["bottom center" if e else "top center" for e in baixo],
                            textfont=dict(size=10, color=tx["secondary"]), hoverinfo="skip", showlegend=False,
                            cliponaxis=False, visible=not grupos)
        sup_cats = [c for c in cats if d[d["valor_1"] == c]["suprimido"].any()]
        if sup_cats:
            fig.add_scatter(x=[0] * len(sup_cats), y=sup_cats, mode="text", text=["n<10"] * len(sup_cats),
                            textposition="middle right", textfont=dict(size=10, color=tx["muted"]),
                            hovertext=["suprimido (n<10) em ao menos uma série"] * len(sup_cats), hoverinfo="text",
                            showlegend=False, visible=not grupos)
        grupos.append(list(range(i0, len(fig.data))))
        extras.append({"yaxis.categoryarray": cats})
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=extras[0]["yaxis.categoryarray"],
                     autorange="reversed", showgrid=True, griddash="dot", automargin=True)
    fig.update_yaxes(ticklabelstandoff=10)
    fig.update_xaxes(**eixo, range=[-xmax * 0.04, xmax * 1.1], title=dict(text=cfg.get("eixo", ""), font=dict(size=11)))
    fig.update_layout(legend=dict(y=1.02, yanchor="bottom", x=0, xanchor="left"), margin=dict(t=36), dragmode=False)
    if len(dims) > 1:
        fig.update_layout(updatemenus=_menu(dims, _vis(grupos, len(fig.data)), T, extras),
                          legend=dict(y=1.0, x=1, xanchor="right"))
    return fig


def linhas_categoria(df, cfg, T):
    """Uma linha por série ao longo de categorias ordenadas (ex.: faixas de idade), com IC em cada ponto."""
    cores = _cores(T)
    fig = go.Figure(layout=_base(T, cfg))
    e1 = df["estrato_1"].iloc[0]
    cats = _ordenar(df["valor_1"].unique().tolist(), e1)
    for s in [s for s in df["valor_2"].unique().tolist() if str(s) not in ("", "nan")]:
        g = df[(df["valor_2"] == s) & ~df["suprimido"]].set_index("valor_1").reindex(cats).dropna(subset=["estimativa"]).reset_index()
        c = cores.get(s, T["categorical"]["light"][0])
        fig.add_scatter(x=g["valor_1"], y=g["estimativa"].to_numpy(float), mode="lines+markers", name=s,
                        line=dict(color=c, width=2.5), marker=dict(size=9, color=c, line=dict(color="#FFFFFF", width=1)),
                        error_y=dict(type="data", symmetric=False, array=(g["ic_sup"] - g["estimativa"]).to_numpy(float),
                                     arrayminus=(g["estimativa"] - g["ic_inf"]).to_numpy(float), color=c, thickness=1.2, width=4),
                        hovertext=[_hover(r) for _, r in g.iterrows()], hoverinfo="text")
    sup = df[df["suprimido"]]
    if len(sup):
        fig.add_scatter(x=sup["valor_1"], y=[0] * len(sup), mode="text", text=["n<10"] * len(sup),
                        textposition="top center", textfont=dict(size=10, color=T["text"]["light"]["muted"]),
                        hoverinfo="skip", showlegend=False)
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=cats, showgrid=False)
    fig.update_yaxes(tickformat=_fmt_pct_eixo(float(df["ic_sup"].max())), rangemode="tozero",
                     title=dict(text=cfg.get("eixo", ""), font=dict(size=11)))
    fig.update_layout(legend=dict(y=1.02, yanchor="bottom", x=0, xanchor="left"), margin=dict(t=36))
    return fig


def empilhada_100(df, cfg, T):
    """Uma barra de 100% por dimensão (composição), todas visíveis ao mesmo tempo; o IC fica na dica."""
    cores = _cores(T)
    fig = go.Figure(layout=_base(T, cfg))
    dims = _dims(df, cfg)
    seq = T["sequential"]["teal"]
    cat = T["categorical"]["light"]
    for dim in dims:
        d = df[df["estrato_1"] == dim]
        cats = _ordenar(d["valor_1"].tolist(), dim, dict(zip(d["valor_1"], d["estimativa"])))
        if dim == "Faixa etária":
            pal = [seq[k] for k in ("200", "400", "500", "700", "800")]
        elif dim == "Raça/cor":
            pal = cat
        else:
            pal = [cores.get(c, cat[i % len(cat)]) for i, c in enumerate(cats)]
        for i, c in enumerate(cats):
            r = d[d["valor_1"] == c].iloc[0]
            if r["suprimido"]:
                continue
            v = float(r["estimativa"])
            cor_c = T["special"]["sem_informacao"] if c == "Sem informação" else pal[i % len(pal)]
            fig.add_bar(x=[v], y=[dim], orientation="h", name=c, showlegend=False,
                        marker=dict(color=cor_c, line=dict(color="#FFFFFF", width=1.5), cornerradius=T["layout"]["corner_radius_px"]),
                        text=[f"{c}<br>{_fmt(v, 'pct')}" if v >= 0.09 else ""], textposition="inside",
                        insidetextanchor="middle", textangle=0, textfont=dict(size=11),
                        hovertext=[_hover(r)], hoverinfo="text")
        sup = d[d["suprimido"]]
        if len(sup):
            fig.add_scatter(x=[1.0], y=[dim], mode="text", text=["n<10: " + ", ".join(sup["valor_1"])],
                            textposition="middle right", textfont=dict(size=10, color=T["text"]["light"]["muted"]),
                            hoverinfo="skip", showlegend=False, cliponaxis=False)
    fig.update_yaxes(type="category", categoryorder="array", categoryarray=dims, autorange="reversed", showgrid=False)
    fig.update_xaxes(tickformat=".0%", range=[0, 1], title=dict(text=cfg.get("eixo", ""), font=dict(size=11)))
    fig.update_layout(barmode="stack", bargap=0.38, margin=dict(t=16), uniformtext=dict(minsize=9, mode="hide"))
    return fig


TIPOS = {"linha_ano": linha_ano, "pontos_ic": pontos_ic, "barras_h": barras_h,
         "barras_agrupadas": barras_agrupadas, "mapa_uf": mapa_uf, "funil_jornada": funil_jornada,
         "linha_horizonte": linha_horizonte, "pontos_dim": pontos_dim, "halteres": halteres,
         "linhas_categoria": linhas_categoria, "empilhada_100": empilhada_100}
