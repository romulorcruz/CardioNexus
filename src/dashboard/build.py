"""Camada 4a — Gera o dashboard como UM arquivo HTML autocontido (dashboard/README.md).

Lê apenas: dashboard/paineis.yaml, design/tokens.json, design/fonts e outputs/agregados/*.csv.
Saída: outputs/dashboard/cardionexus_dashboard.html
"""
from __future__ import annotations

import base64
import html
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.io as pio
import yaml
from plotly.offline import get_plotlyjs

from src import config as C
from src.dashboard.graficos import TIPOS, _fmt

PLOTLY_CFG = {"displaylogo": False, "responsive": True, "displayModeBar": False}
ACHADOS_LOCAIS = C.OUT / "achados.yaml"   # frases-achado ainda não validadas (fora do Git)

MACRO_STEPPER = [
    ("Ato 1 · Funil da Jornada", "ato1", ""),
    ("Ato 2 · Hospital & Território", "ato2", ""),
    ("Ato 3 · Paradoxo Pós-Alta", "ato3", "alert"),
    ("Ato 4 · Impacto SUS & Limites", "ato4", ""),
]


def _fontes_css() -> str:
    regras = []
    fontes = [
        ("Inter", "inter/web", "woff2", "woff2", [(400, "Inter-Regular"), (500, "Inter-Medium"), (600, "Inter-SemiBold"), (700, "Inter-Bold")]),
        ("Montserrat", "montserrat", "ttf", "truetype", [(400, "Montserrat-Regular"), (500, "Montserrat-Medium"), (600, "Montserrat-SemiBold"), (700, "Montserrat-Bold")]),
        ("IBM Plex Mono", "ibm-plex-mono/web", "woff2", "woff2", [(400, "IBMPlexMono-Regular"), (500, "IBMPlexMono-Medium"), (600, "IBMPlexMono-SemiBold")]),
    ]
    for fam, sub, ext, fmt, pesos in fontes:
        for peso, arq in pesos:
            p = C.RAIZ / "design" / "fonts" / sub / f"{arq}.{ext}"
            if p.exists():
                b64 = base64.b64encode(p.read_bytes()).decode()
                regras.append(f"@font-face{{font-family:'{fam}';font-weight:{peso};font-style:normal;"
                              f"src:url(data:font/{ext};base64,{b64}) format('{fmt}');}}")
    return "\n".join(regras)


def _css(T) -> str:
    s, t, b = T["surface"]["light"], T["text"]["light"], T["brand"]
    ty = T["typography"]
    sz = ty["size_px_dashboard"]
    ch = T["shape"]["chamfer"]["px"]
    ecg = T["cardio"]["ecg_grid"]
    f_body = ", ".join(f"'{x}'" if " " in x else x for x in ty["family"])
    f_title = ", ".join(f"'{x}'" if " " in x else x for x in ty["title_family"])
    f_mono = ", ".join(f"'{x}'" if " " in x else x for x in ty["mono_family"])
    return f"""
:root{{--bg:{s['bg']};--panel:{s['panel']};--border:{s['border']};--filete:{s['filete']};--ink:{t['primary']};--ink2:{t['secondary']};
--muted:{t['muted']};--navy:{b['navy']};--teal:{b['teal']};--crimson:{b['crimson']};--amber:{T['categorical']['light'][1]};
--selo-n-bg:{s['selo_nucleo_bg']};--selo-n-fg:{s['selo_nucleo_fg']};--selo-e-bg:{s['selo_exp_bg']};--selo-e-fg:{s['selo_exp_fg']};
--aviso-borda:{s['aviso_borda']};--cut:{ch['achado']}px;}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:{f_body};font-size:{sz['body']}px;line-height:1.55}}
.mono{{font-family:{f_mono};font-variant-numeric:tabular-nums}}
.wrap{{max-width:{T['layout']['conteudo_max_px']}px;margin:0 auto;padding:0 32px}}
.aviso-topo{{background:var(--selo-e-bg);color:var(--selo-e-fg);font-family:{f_mono};font-size:12px;text-align:center;padding:8px 16px;border-bottom:1px solid var(--aviso-borda)}}

/* Hero editorial com papel milimetrado clínico */
header.hero{{background-color:var(--bg);
background-image:linear-gradient(to right,{ecg['minor_color']} 1px,transparent 1px),linear-gradient(to bottom,{ecg['minor_color']} 1px,transparent 1px),
linear-gradient(to right,{ecg['major_color']} 1px,transparent 1px),linear-gradient(to bottom,{ecg['major_color']} 1px,transparent 1px);
background-size:{ecg['minor_px']}px {ecg['minor_px']}px,{ecg['minor_px']}px {ecg['minor_px']}px,{ecg['major_px']}px {ecg['major_px']}px,{ecg['major_px']}px {ecg['major_px']}px;
padding:44px 0 24px;border-bottom:1px solid var(--filete)}}
.hero-top{{display:flex;gap:32px;align-items:flex-start;justify-content:space-between}}
.hero .tag{{display:inline-flex;align-items:center;gap:8px;font-family:{f_mono};font-size:{sz['mono_label']}px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);margin-bottom:10px}}
.hero .tag::before{{content:"";width:8px;height:8px;border:2px solid var(--teal);border-radius:50%}}
.hero h1{{font-family:{f_title};font-size:{sz['display_hero']}px;line-height:1.12;margin:0 0 12px;font-weight:700;max-width:860px;letter-spacing:-.02em;color:var(--navy);text-wrap:balance}}
.hero .logo{{flex:0 0 auto;padding-top:6px}}
.hero .logo img{{display:block;height:76px;width:auto}}
.hero p.sub{{margin:0;color:var(--ink2);font-size:{sz['body']}px;max-width:700px}}
.hero .links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}
.hero .links a{{color:var(--navy);text-decoration:none;font-family:{f_mono};font-size:{sz['mono_label']}px;border:1px solid var(--filete);background:var(--bg);padding:5px 12px}}
.hero .links a:hover{{border-color:var(--teal);color:var(--teal)}}

/* Pulso ECG real no topo */
.pulse-wrap{{margin:28px 0 4px;padding:14px 18px 6px;background:rgba(255,255,255,.82);border:1px solid var(--filete)}}
.pulse-svg{{width:100%;height:auto;display:block;overflow:visible}}
.pulse-svg .pk{{font-family:{f_mono};font-size:12px;font-weight:600;letter-spacing:.06em;fill:var(--navy)}}
.pulse-svg .ps{{font-family:{f_body};font-size:12px;fill:var(--ink2)}}
.pulse-svg .pv{{font-family:{f_title};font-size:15px;font-weight:700;font-variant-numeric:tabular-nums}}
.pulse-svg .pa{{font-family:{f_mono};font-size:12px}}

/* Faixa escura marinho de ancoragem para os 4 Sinais Vitais (KPIs em trilha) */
.kpis-band{{background:var(--navy);color:#fff;padding:30px 0 32px;border-bottom:3px solid var(--crimson)}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:22px}}
.kpi{{position:relative;padding-left:16px;border-left:2px solid rgba(255,255,255,.22)}}
.kpi::before{{content:"";position:absolute;left:-6px;top:3px;width:10px;height:10px;border-radius:50%;background:var(--navy);border:2.5px solid #fff}}
.kpi.alert{{border-left-color:var(--crimson)}}
.kpi.alert::before{{background:var(--crimson);border-color:var(--crimson)}}
.kpi .v{{font-family:{f_title};font-size:{sz['kpi']}px;font-weight:700;line-height:1.05;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:#fff}}
.kpi.alert .v{{color:#FF6B8B}}
.kpi .l{{font-size:{sz['small']}px;color:#D5E3EF;margin-top:4px}}
.kpi .c{{font-family:{f_mono};font-size:{sz['mono_note']}px;color:#9AB0C4;margin-top:3px;font-variant-numeric:tabular-nums;min-height:16px}}

/* Navegação em circuito (Stepper enxuto) */
nav.stepper{{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--filete)}}
.stepper-inner{{display:flex;align-items:center;justify-content:space-between;padding:12px 0;gap:8px;overflow-x:auto}}
.step{{display:flex;align-items:center;gap:8px;text-decoration:none;color:var(--ink2);font-family:{f_mono};font-size:{sz['mono_label']}px;white-space:nowrap}}
.step .node{{width:11px;height:11px;border-radius:50%;border:2px solid var(--muted);background:var(--bg);flex:0 0 auto}}
.step.ativo{{color:var(--navy);font-weight:600}}
.step.ativo .node{{background:var(--navy);border-color:var(--navy)}}
.step.alert .node{{border-color:var(--crimson)}}
.step.exp .node{{border-color:var(--amber)}}
.seg{{flex:1 1 20px;height:2px;background:var(--filete);min-width:14px}}

/* Seções editoriais limpas */
section.sec{{padding:64px 0 0}}
.sh{{display:flex;align-items:baseline;gap:18px;margin-bottom:20px;border-bottom:1px solid var(--border);padding-bottom:10px}}
.sh-code{{display:inline-flex;align-items:center;gap:8px;font-family:{f_mono};font-size:{sz['mono_label']}px;color:var(--ink2);letter-spacing:.04em;text-transform:uppercase;white-space:nowrap}}
.sh-code .n{{width:9px;height:9px;border-radius:50%;border:2.5px solid var(--navy);background:var(--bg)}}
.sh h2{{font-family:{f_title};font-size:{sz['section']}px;font-weight:700;margin:0;color:var(--navy)}}
.grid{{display:grid;grid-template-columns:repeat(12,1fr);gap:20px}}

/* Moldura chanfrada de duas camadas (zero sombra) */
.card{{position:relative;background:var(--bg);padding:20px 22px 16px;display:flex;flex-direction:column;min-width:0;--b:var(--filete);--bw:1.5px}}
.card.focus{{--b:var(--crimson);--bw:2px}}
.card.exp{{--b:var(--amber);--bw:1.5px;background:var(--panel)}}
.card::before,.card::after{{content:"";position:absolute;inset:0;pointer-events:none;clip-path:polygon(var(--cut) 0,100% 0,100% calc(100% - var(--cut)),calc(100% - var(--cut)) 100%,0 100%,0 var(--cut))}}
.card::before{{background:var(--b);z-index:0}}
.card::after{{inset:var(--bw);background:var(--bg);z-index:0;clip-path:polygon(calc(var(--cut) - 1px) 0,100% 0,100% calc(100% - var(--cut) + 1px),calc(100% - var(--cut) + 1px) 100%,0 100%,0 calc(var(--cut) - 1px))}}
.card.exp::after{{background:var(--panel)}}
.card>*{{position:relative;z-index:1}}

.fhead{{display:flex;align-items:center;gap:10px;margin-bottom:8px}}
.fhead .code{{font-family:{f_mono};font-size:{sz['mono_label']}px;font-weight:600;color:var(--navy)}}
.card.focus .fhead .code{{color:var(--crimson)}}
.fhead .trace{{flex:1;height:1px;background:var(--filete)}}
.selo{{font-family:{f_mono};font-size:{sz['mono_note']}px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;padding:2px 10px 2px 12px;
background:linear-gradient(var(--teal),var(--teal)) left/2px 100% no-repeat,var(--selo-n-bg);color:var(--selo-n-fg);
clip-path:polygon(0 0,100% 0,100% calc(100% - {ch['selo']}px),calc(100% - {ch['selo']}px) 100%,0 100%)}}
.card.focus .selo{{background:linear-gradient(var(--crimson),var(--crimson)) left/2px 100% no-repeat,{T['sequential']['crimson']['100']};color:{T['sequential']['crimson']['700']}}}
.selo.exploratorio{{background:linear-gradient(var(--amber),var(--amber)) left/2px 100% no-repeat,var(--selo-e-bg);color:var(--selo-e-fg)}}

.card h3{{font-family:{f_title};font-size:{sz['finding']}px;line-height:1.25;margin:0 0 4px;font-weight:700;color:var(--navy);text-wrap:balance}}
.card .q{{font-size:{sz['small']}px;color:var(--ink2);margin:0 0 8px}}
.card .texto{{font-size:14px;color:var(--ink);white-space:pre-line}}
.foot{{margin-top:auto;padding-top:10px;border-top:1px dashed var(--filete);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}
.foot .nota-curta{{font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--ink2)}}
.btn-drawer{{border:1px solid var(--filete);background:var(--bg);color:var(--navy);padding:5px 10px;font-family:{f_mono};font-size:{sz['mono_note']}px;cursor:pointer}}
.btn-drawer:hover{{border-color:var(--teal);color:var(--teal)}}

/* Gaveta lateral (Slide-over Drawer) */
.drawer-bg{{position:fixed;inset:0;background:rgba(12,45,82,.28);display:none;justify-content:flex-end;z-index:50}}
.drawer-bg.open{{display:flex}}
.drawer{{width:min(540px,94vw);background:var(--bg);height:100%;border-left:2px solid var(--navy);padding:26px;overflow-y:auto}}
.drawer h3{{font-family:{f_title};margin:8px 0 6px;font-size:18px;color:var(--navy)}}
.dr-meta{{display:grid;gap:10px;margin:12px 0 18px}}
.dr-b{{border-left:3px solid var(--teal);background:var(--panel);padding:8px 12px}}
.dr-b.lim{{border-left-color:var(--amber)}}
.dr-b .mono{{font-size:10.5px;letter-spacing:.08em;color:var(--ink2);font-weight:600}}
.dr-b p{{margin:3px 0 0;font-size:13px;color:var(--ink)}}
.dr-t{{display:block;font-size:10.5px;letter-spacing:.06em;color:var(--muted);margin-bottom:6px}}
.drawer table{{width:100%;border-collapse:collapse;font-family:{f_mono};font-size:{sz['mono_note']}px}}
.drawer th,.drawer td{{text-align:left;padding:5px 6px;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums}}
.drawer th{{color:var(--ink2);font-weight:600}}
.hatch-cell{{background:repeating-linear-gradient(-45deg,#fff,#fff 3px,#E3E8EE 3px,#E3E8EE 5px);color:var(--muted);font-weight:600}}

/* Cartões de leitura (Q1–Q3): itens rotulados em vez de parágrafo corrido */
.q-kicker{{font-family:{f_mono};font-size:{sz['mono_note']}px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--teal)}}
.qcard.alerta .q-kicker{{color:{T['sequential']['crimson']['700']}}}
.qcard.alerta .fhead .code{{color:{T['sequential']['crimson']['700']}}}
.qcard h3{{margin-bottom:12px}}
ul.qi{{list-style:none;margin:0;padding:0;display:grid;gap:0}}
ul.qi li{{display:grid;grid-template-columns:22px 1fr;gap:8px;padding:9px 0;border-top:1px solid var(--border);font-size:13.5px;line-height:1.5}}
ul.qi li:first-child{{border-top:0;padding-top:2px}}
ul.qi li b{{display:block;font-family:{f_title};font-size:13px;color:var(--navy);margin-bottom:1px}}
ul.qi li span{{color:var(--ink)}}
.qi-m{{width:9px;height:9px;margin-top:6px;border-radius:50%;border:2.5px solid var(--teal);background:var(--bg)}}
ul.qi.alerta .qi-m{{border-radius:0;transform:rotate(45deg);width:8px;height:8px;border-color:var(--amber);background:var(--selo-e-bg)}}
ul.qi.passos .qi-m{{width:auto;height:auto;border:0;margin-top:1px;border-radius:0;font-family:{f_mono};font-size:11px;font-weight:600;color:var(--teal);background:none}}

/* Rodapé de método: PICOT em fluxo + três blocos com selos */
footer{{margin-top:72px;background:var(--panel);border-top:1px solid var(--filete);padding:32px 0 36px;font-size:12.5px;color:var(--ink2)}}
footer .mh{{display:flex;align-items:center;gap:12px;margin-bottom:14px}}
footer .mh .mono{{font-size:11px;font-weight:600;letter-spacing:.08em;color:var(--navy)}}
footer .mh .trace{{flex:1;height:1px;background:var(--filete)}}
ol.picot{{list-style:none;margin:0 0 26px;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:0;counter-reset:none}}
ol.picot li{{position:relative;display:grid;grid-template-columns:34px 1fr;gap:10px;padding:12px 16px 12px 12px;background:var(--bg);border:1px solid var(--filete);border-left-width:0}}
ol.picot li:first-child{{border-left-width:1px}}
ol.picot li:not(:last-child)::after{{content:"";position:absolute;right:-6px;top:22px;width:10px;height:10px;background:var(--bg);border-top:1px solid var(--filete);border-right:1px solid var(--filete);transform:rotate(45deg);z-index:1}}
ol.picot .pl{{width:34px;height:34px;display:flex;align-items:center;justify-content:center;background:var(--navy);color:#fff;font-family:{f_title};font-weight:700;font-size:16px}}
ol.picot b{{display:block;font-family:{f_title};font-size:13px;color:var(--navy);margin-bottom:2px}}
ol.picot span{{display:block;font-size:12px;line-height:1.45;color:var(--ink2)}}
footer .cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}}
.mbox{{background:var(--bg);border:1px solid var(--filete);border-top:3px solid var(--navy);padding:14px 16px}}
.mbox h4{{font-family:{f_title};margin:0 0 8px;font-size:14px;color:var(--navy)}}
.mbox p{{margin:8px 0 0;line-height:1.55}}
ul.mchips{{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}}
ul.mchips li{{font-family:{f_mono};font-size:10.5px;font-weight:600;color:var(--navy);background:var(--selo-n-bg);border-left:2px solid var(--teal);padding:2px 8px}}
.aviso{{margin-top:16px;font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--muted)}}
@media (max-width:900px){{.grid{{grid-template-columns:1fr}}.card{{grid-column:auto!important}}.kpis{{grid-template-columns:1fr 1fr}}footer .cols,ol.picot{{grid-template-columns:1fr}}ol.picot li{{border-left-width:1px;border-top-width:0}}ol.picot li:first-child{{border-top-width:1px}}ol.picot li::after{{display:none}}.pulse-wrap{{padding:10px 8px 4px;overflow-x:auto}}.pulse-svg{{min-width:640px}}.hero h1{{font-size:28px}}.hero-top{{flex-direction:column-reverse}}.hero .logo img{{height:60px}}}}
@media print{{nav.stepper,.btn-drawer,.drawer-bg{{display:none}}.card{{break-inside:avoid}}.kpis-band{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
"""


def _titulo(t: str) -> str:
    return html.escape(t.replace("[ACHADO A VALIDAR]", "").replace("[A VALIDAR]", "").strip())


def _achados_locais(cfg) -> None:
    """Sobrepõe títulos/textos com outputs/achados.yaml, se existir (rascunho local, nunca versionado)."""
    if not ACHADOS_LOCAIS.exists():
        return
    loc = yaml.safe_load(ACHADOS_LOCAIS.read_text(encoding="utf-8")) or {}
    for p in cfg["paineis"]:
        if p["id"] in loc:
            p["texto" if p["grafico"] == "texto" else "titulo"] = loc[p["id"]]


def _png_b64(caminho) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(caminho).read_bytes()).decode()


def _pulso_svg() -> str:
    """Desenha o pulso do topo com a série anual real agregada de D1_volume_ano.csv."""
    p = C.AGREG / "D1_volume_ano.csv"
    if not p.exists():
        return ""
    df = pd.read_csv(p)
    tot = df.groupby("valor_1", as_index=False)["estimativa"].sum().sort_values("valor_1")
    if tot.empty:
        return ""
    anos = [str(x) for x in tot["valor_1"]]
    vals = tot["estimativa"].astype(float).tolist()
    n = len(anos)
    parcial = anos[-1] == "2025"          # último ano sujeito a incompletude na origem (AGENTS.md §5)
    # Escala vertical: faixa 0,8×min – 1,05×max (sparkline rotulada; cada nó traz o valor exato).
    lo, hi = min(vals) * 0.8, max(vals) * 1.05
    span = max(hi - lo, 1.0)
    X0, X1, Y_TOP, Y_BASE = 150, 1060, 30, 88
    xs = [X0 + i * ((X1 - X0) / max(n - 1, 1)) for i in range(n)]
    ys = [Y_BASE - ((v - lo) / span) * (Y_BASE - Y_TOP) for v in vals]
    k_solido = n - 1 if parcial else n
    pts_solido = " ".join(f"{xs[i]:.1f},{ys[i]:.1f}" for i in range(k_solido))
    area = (f"{xs[0]:.1f},{Y_BASE} " + pts_solido + f" {xs[k_solido - 1]:.1f},{Y_BASE}") if k_solido >= 2 else ""
    fmt = lambda v: f"{int(round(v)):,}".replace(",", ".")
    marcas = []
    for i, (yr, val, x, y) in enumerate(zip(anos, vals, xs, ys)):
        ultimo_completo = i == k_solido - 1
        incompleto = parcial and i == n - 1
        cor = "#CF1F4A" if ultimo_completo else "#00959F"
        titulo = f"{yr}{' (dados incompletos)' if incompleto else ''}: {fmt(val)} AIH"
        marcas.append(f"<line x1='{x:.1f}' y1='{y:.1f}' x2='{x:.1f}' y2='{Y_BASE}' stroke='#C9D3DD' stroke-width='1' stroke-dasharray='2,3'/>")
        if incompleto:
            marcas.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5' fill='#FFFFFF' stroke='#7A8A99' stroke-width='2' stroke-dasharray='2,2'><title>{html.escape(titulo)}</title></circle>")
        elif ultimo_completo:
            marcas.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='11' fill='none' stroke='{cor}' stroke-width='1.5' opacity='0.3'/>")
            marcas.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5.5' fill='{cor}'><title>{html.escape(titulo)}</title></circle>")
        else:
            marcas.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5' fill='#FFFFFF' stroke='{cor}' stroke-width='2.5'><title>{html.escape(titulo)}</title></circle>")
        anc = "end" if i == n - 1 else ("start" if i == 0 else "middle")
        cor_v = "#7A8A99" if incompleto else "#0C2D52"
        marcas.append(f"<text x='{x:.1f}' y='{y - 13:.1f}' text-anchor='{anc}' class='pv' fill='{cor_v}'>{fmt(val)}</text>")
        rot = f"{yr} · incompleto" if incompleto else yr
        cor_a = "#7A8A99" if incompleto else "#4A5B6C"
        marcas.append(f"<text x='{x:.1f}' y='{Y_BASE + 18}' text-anchor='{anc}' class='pa' fill='{cor_a}'>{rot}</text>")
    seg_parcial = (f"<line x1='{xs[-2]:.1f}' y1='{ys[-2]:.1f}' x2='{xs[-1]:.1f}' y2='{ys[-1]:.1f}' "
                   f"stroke='#7A8A99' stroke-width='2' stroke-dasharray='4,5'/>") if parcial and n >= 2 else ""
    return f"""<div class="pulse-wrap">
      <svg class="pulse-svg" viewBox="0 0 1100 112" preserveAspectRatio="xMidYMid meet" role="img"
           aria-label="Internações isquêmicas por ano na coorte, 2022 a 2025">
        <defs><linearGradient id="pulseGrad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#0C2D52"/><stop offset="100%" stop-color="#00959F"/></linearGradient>
          <linearGradient id="pulseArea" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#00959F" stop-opacity="0.16"/><stop offset="100%" stop-color="#00959F" stop-opacity="0"/></linearGradient></defs>
        <text x="0" y="40" class="pk">INTERNAÇÕES / ANO</text>
        <text x="0" y="58" class="ps">AIH distintas no SIH</text>
        <text x="0" y="74" class="ps">coorte I20–I25</text>
        <line x1="{X0 - 20}" y1="{Y_BASE}" x2="{X1 + 20}" y2="{Y_BASE}" stroke="#C9D3DD" stroke-width="1"/>
        {f'<polygon points="{area}" fill="url(#pulseArea)"/>' if area else ''}
        <polyline fill="none" stroke="url(#pulseGrad)" stroke-width="2.5" stroke-linejoin="round" points="{pts_solido}"/>
        {seg_parcial}{''.join(marcas)}
      </svg></div>"""


def _tabela(df: pd.DataFrame) -> str:
    linhas = []
    for _, r in df.head(60).iterrows():
        if r["tipo"] == "contagem":
            est = f"{int(round(r['estimativa'])):,}".replace(",", ".") if not r["suprimido"] else "n<10"
            ic = ""
        elif r["tipo"] == "proporcao" and "letalidade" in str(r.get("metrica", "")):
            est = _pct2(r["estimativa"]) if not r["suprimido"] else "n<10"
            ic = "" if r["suprimido"] or pd.isna(r["ic_inf"]) else f"{_pct2(r['ic_inf'])} – {_pct2(r['ic_sup'])}"
        else:
            un = "pct" if r["tipo"] == "proporcao" else r["unidade"]
            est = _fmt(r["estimativa"], un) if not r["suprimido"] else "n<10"
            ic = "" if r["suprimido"] or pd.isna(r["ic_inf"]) else f"{_fmt(r['ic_inf'], un)} – {_fmt(r['ic_sup'], un)}"
        n = "" if pd.isna(r["denominador"]) or r["tipo"] == "taxa" else f"{int(r['denominador']):,}".replace(",", ".")
        v2 = "" if str(r.get("valor_2", "")) in ("", "nan") else html.escape(str(r["valor_2"]))
        cls = " class='hatch-cell'" if r["suprimido"] else ""
        linhas.append(f"<tr><td>{html.escape(str(r['estrato_1']))}</td><td>{html.escape(str(r['valor_1']))}</td>"
                      f"<td>{v2}</td><td{cls}>{est}</td><td{cls}>{ic}</td><td>{n}</td></tr>")
    return ("<table><thead><tr><th>Estrato</th><th>Categoria</th><th>Série</th>"
            "<th>Estimativa</th><th>IC 95% / P25–P75</th><th>Denominador</th></tr></thead><tbody>"
            + "".join(linhas) + "</tbody></table>")


def _pct2(v: float) -> str:
    return f"{100 * v:.2f}%".replace(".", ",")


def _kpis(cfg) -> str:
    k = pd.read_csv(C.AGREG / "K_kpis.csv")
    cards = []
    for item in cfg["kpis"]:
        r = k[k["metrica"] == item["metrica"]].iloc[0]
        if r["suprimido"] or pd.isna(r["estimativa"]):
            v = "n<10"
        elif item["formato"] == "inteiro":
            v = f"{int(r['estimativa']):,}".replace(",", ".")
        elif item["formato"] == "pct":
            v = _pct2(r["estimativa"])
        else:
            v = _fmt(r["estimativa"], "R$")
        ctx = item.get("contexto", "")
        if not r["suprimido"] and not pd.isna(r["ic_inf"]):
            un = "pct" if item["formato"] == "pct" else "R$"
            rot = "IC 95%" if un == "pct" else "P25–P75"
            f = _pct2 if un == "pct" else (lambda x: _fmt(x, "R$"))
            ctx = f"{rot} {f(r['ic_inf'])} – {f(r['ic_sup'])}"
        cls = "kpi alert" if item["metrica"] == "letalidade_aih" else "kpi"
        cards.append(f"<div class='{cls}'><div class='v'>{v}</div><div class='l'>{html.escape(item['rotulo'])}</div>"
                     f"<div class='c'>{html.escape(ctx)}</div></div>")
    return "<section class='kpis-band'><div class='wrap'><div class='kpis'>" + "".join(cards) + "</div></div></section>"


def _card_texto(p: dict, larg: int) -> str:
    """Cartão de leitura (Q1–Q3). `texto` pode ser uma string (parágrafo) ou uma lista de itens
    {rotulo, texto}; `estilo` = lista | alerta | passos muda só o marcador de cada item."""
    estilo = p.get("estilo", "lista")
    kicker = html.escape(p.get("rotulo", ""))
    corpo = p.get("texto", "")
    if isinstance(corpo, list):
        itens = []
        for i, it in enumerate(corpo, 1):
            rot, txt = (it.get("rotulo", ""), it.get("texto", "")) if isinstance(it, dict) else ("", str(it))
            marca = f"<span class='qi-m'>{i:02d}</span>" if estilo == "passos" else "<span class='qi-m'></span>"
            itens.append(f"<li>{marca}<div>{f'<b>{html.escape(rot)}</b>' if rot else ''}"
                         f"<span>{_titulo(txt)}</span></div></li>")
        corpo_html = f"<ul class='qi {estilo}'>{''.join(itens)}</ul>"
    else:
        corpo_html = f"<div class='texto'>{_titulo(corpo)}</div>"
    return (f"<div class='card qcard {estilo}' style='grid-column:span {larg}' id='{p['id']}'>"
            f"<div class='fhead'><span class='code'>{p['id']}</span><span class='trace'></span>"
            f"{f'<span class=q-kicker>{kicker}</span>' if kicker else ''}</div>"
            f"<h3>{_titulo(p['titulo'])}</h3>{corpo_html}</div>")


PICOT_ROT = {"P": "População", "I": "Exposição", "C": "Comparação", "O": "Desfechos", "T": "Tempo"}


def _rodape(meta: dict, gerado: str, aviso_rodape: str) -> str:
    picot = "".join(
        f"<li><span class='pl'>{html.escape(k)}</span><div><b>{PICOT_ROT.get(k, k)}</b>"
        f"<span>{html.escape(v)}</span></div></li>" for k, v in meta["picot"].items())
    return f"""<footer><div class="wrap">
<div class="mh"><span class="mono">PERGUNTA DO ESTUDO · PICOT</span><span class="trace"></span></div>
<ol class="picot">{picot}</ol>
<div class="cols">
<div class="mbox"><h4>Método</h4>
  <ul class="mchips"><li>Descritivo</li><li>Linkage SIH–SIA</li><li>1 AIH = 1 internação</li></ul>
  <p>Estudo descritivo na coorte Nexus Cardiometabólico (linkage determinístico SIH–SIA, DATASUS). Internações deduplicadas por AIH; letalidade padronizada pelo método direto (faixa etária × sexo); IC 95% de Wilson (proporções) e Poisson exato (taxas).</p></div>
<div class="mbox"><h4>Proteção de dados</h4>
  <ul class="mchips"><li>Só agregados</li><li>n &lt; 10 suprimido</li><li>Supressão complementar</li></ul>
  <p>Apenas dados agregados. Células com numerador, denominador ou complemento &lt; 10 suprimidas, com supressão complementar. Nenhum dado individual neste arquivo.</p></div>
<div class="mbox"><h4>Fontes e relato</h4>
  <ul class="mchips"><li>Nexus · PDS 2026</li><li>RECORD / RECORD-PE</li></ul>
  <p>Base Nexus Cardiometabólico (Oliveira et al., <em>Pharmacoepidemiology and Drug Safety</em>, 2026; doi:10.1002/pds.70391). Relato estruturado segundo as diretrizes RECORD e RECORD-PE. Atualizado em {gerado}.</p></div>
</div><p class="aviso">{html.escape(aviso_rodape)}</p></div></footer>"""


def _stepper() -> str:
    itens = []
    for i, (rot, alvo, cls) in enumerate(MACRO_STEPPER):
        if i > 0:
            itens.append("<span class='seg'></span>")
        itens.append(f"<a href='#{alvo}' class='step {cls}' data-sec='{alvo}'><span class='node'></span>{html.escape(rot)}</a>")
    return f"<nav class='stepper' aria-label='Trajetória clínica'><div class='wrap stepper-inner'>{''.join(itens)}</div></nav>"


def construir(saida: Path | None = None, links: list[tuple[str, str]] | None = None,
              aviso: str | None = None, noindex: bool = False) -> str:
    """Gera o HTML. Para o site público: `saida` (arquivo), `links` [(rótulo, href)] no cabeçalho,
    `aviso` (faixa de status no topo) e `noindex` (pede aos buscadores que não indexem)."""
    cfg = yaml.safe_load(C.DASH_CFG.read_text(encoding="utf-8"))
    _achados_locais(cfg)
    T = json.loads(C.TOKENS.read_text(encoding="utf-8"))
    C.DASH_OUT.mkdir(parents=True, exist_ok=True)
    meta = cfg["meta"]
    secoes_html, drawer_data = [], {}
    for sec in cfg["secoes"]:
        cards = []
        for p in [x for x in cfg["paineis"] if x["secao"] == sec["id"]]:
            larg = int(p.get("largura", 6))
            if p["grafico"] == "texto":
                cards.append(_card_texto(p, larg))
                continue
            df = pd.read_csv(C.AGREG / p["tabela"])
            fig = TIPOS[p["grafico"]](df, p, T)
            div = pio.to_html(fig, full_html=False, include_plotlyjs=False, config=PLOTLY_CFG, div_id=f"fig_{p['id']}")
            selo = p.get("selo", "núcleo")
            cls = "exploratorio" if selo.startswith("explor") else "nucleo"
            focus_cls = " focus" if p["id"] in ("P4", "P6") else ""
            exp_cls = " exp" if cls == "exploratorio" else ""
            dados = df[df["metrica"] == p["metrica"]] if p.get("metrica") else df
            drawer_data[p["id"]] = {
                "titulo": _titulo(p["titulo"]),
                "nota": p.get("nota", ""),
                "limitacao": p.get("limitacao", ""),
                "tabela": _tabela(dados),
            }
            nota_curta = html.escape(p.get("limitacao") or p.get("nota") or "")
            cards.append(
                f"<div class='card{exp_cls}{focus_cls}' style='grid-column:span {larg}' id='{p['id']}'>"
                f"<div class='fhead'><span class='code'>{p['id']}</span><span class='trace'></span>"
                f"<span class='selo {cls}'>{html.escape(selo)}</span></div>"
                f"<h3>{_titulo(p['titulo'])}</h3><p class='q'>{html.escape(p.get('pergunta', ''))}</p>{div}"
                f"<div class='foot'><span class='nota-curta'>{nota_curta}</span>"
                f"<button class='btn-drawer' onclick=\"openDrawer('{p['id']}')\">[ + DADOS &amp; MÉTODO ]</button></div></div>")
        num, _, rot = sec["titulo"].partition(" · ")
        denom = f"<p class='sh-denom' style='font-size:12px;color:var(--ink2);margin:4px 0 0'>{html.escape(sec['denominador'])}</p>" if sec.get("denominador") else ""
        secoes_html.append(
            f"<section class='sec' id='{sec['id']}'><div class='wrap'>"
            f"<div class='sh'><span class='sh-code'><span class='n'></span>{html.escape(num)}</span>"
            f"<h2>{html.escape(rot or sec['titulo'])}</h2>{denom}</div>"
            f"<div class='grid'>{''.join(cards)}</div></div></section>")
    gerado = datetime.now().strftime("%d/%m/%Y %H:%M")
    links_html = ("<div class='links'>" + "".join(f"<a href='{h}'>{html.escape(r)}</a>" for r, h in links) + "</div>") if links else ""
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex,nofollow">' if noindex else ''}
<title>CardioNexus · Dashboard</title>
<link rel="icon" type="image/png" href="{_png_b64(C.SIMBOLO)}">
<style>{_fontes_css()}{_css(T)}</style>
<script>{get_plotlyjs()}</script>
</head><body>
{f"<div class='aviso-topo'>{html.escape(aviso)}</div>" if aviso else ''}
<header class="hero"><div class="wrap"><div class="hero-top"><div><span class="tag">Evidência de Mundo Real · SUS (2022–2025)</span><h1>{html.escape(meta['titulo'])}</h1>
<p class="sub">{html.escape(meta['subtitulo'])}</p>{links_html}</div><div class="logo"><img src="{_png_b64(C.LOGO)}" alt="Logo CardioNexus"></div></div>{_pulso_svg()}</div></header>
{_kpis(cfg)}
{_stepper()}
<main>{''.join(secoes_html)}</main>
<div class="drawer-bg" id="drawerBg" role="dialog" aria-modal="true" onclick="if(event.target===this)closeDrawer()">
  <div class="drawer">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <span class="mono" id="drCode" style="font-size:11px;color:var(--teal);">DADOS AGREGADOS</span>
      <button class="btn-drawer" onclick="closeDrawer()">FECHAR [ESC]</button>
    </div>
    <h3 id="drTitle"></h3>
    <div class="dr-meta"><div class="dr-b" id="drNotaB"><span class="mono">NOTA</span><p id="drNota"></p></div>
    <div class="dr-b lim" id="drLimB"><span class="mono">LIMITAÇÃO</span><p id="drLim"></p></div></div>
    <span class="mono dr-t">TABELA AGREGADA · CÉLULAS n&lt;10 HACHURADAS</span>
    <div id="drTable"></div>
  </div>
</div>
<script>
var DR_DATA={json.dumps(drawer_data, ensure_ascii=False)};
function openDrawer(id){{var d=DR_DATA[id];if(!d)return;document.getElementById('drCode').textContent=id+' · DADOS AGREGADOS';
document.getElementById('drTitle').textContent=d.titulo;
['Nota','Lim'].forEach(function(k){{var v=k==='Nota'?d.nota:d.limitacao;document.getElementById('dr'+k).textContent=v||'';document.getElementById('dr'+k+'B').style.display=v?'':'none';}});
document.getElementById('drTable').innerHTML=d.tabela;document.getElementById('drawerBg').classList.add('open');}}
function closeDrawer(){{document.getElementById('drawerBg').classList.remove('open');}}
document.addEventListener('keydown',function(e){{if(e.key==='Escape')closeDrawer();}});
(function(){{var links=document.querySelectorAll('nav.stepper a');var obs=new IntersectionObserver(function(es){{
es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('ativo',a.dataset.sec===e.target.id)}})}}}})}},
{{rootMargin:'-40% 0px -55% 0px'}});document.querySelectorAll('section.sec').forEach(function(s){{obs.observe(s)}});}})();
</script>
{_rodape(meta, gerado, T['footer'])}
</body></html>"""
    saida = Path(saida) if saida else C.DASH_OUT / "cardionexus_dashboard.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(doc, encoding="utf-8")
    return str(saida)


if __name__ == "__main__":
    print(construir())
