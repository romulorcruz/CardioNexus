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
from plotly.utils import PlotlyJSONEncoder
import yaml
from plotly.offline import get_plotlyjs

from src import config as C
from src.dashboard.graficos import outros_fatores, DIM_CHAVE, ROT_METRICA, TIPOS, _fmt, nomes_legiveis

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
.hero p.pergunta{{margin:0 0 12px;max-width:760px;padding-left:12px;border-left:2px solid var(--teal);color:var(--ink);font-size:{sz['body']}px;line-height:1.5}}
.hero p.pergunta span{{display:block;font-family:{f_mono};font-size:{sz['mono_note']}px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2);margin-bottom:2px}}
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
.kpis{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:22px}}
.kpi{{position:relative;padding-left:16px;border-left:2px solid rgba(255,255,255,.22);container-type:inline-size}}
.kpi::before{{content:"";position:absolute;left:-8px;top:3px;box-sizing:border-box;width:14px;height:14px;border-radius:50%;background:var(--navy);border:2.5px solid #fff}}
.kpi.alert{{border-left-color:var(--crimson)}}
.kpi.alert::before{{background:var(--crimson);border-color:var(--crimson)}}
.kpi .v{{font-family:{f_title};font-size:min({sz['kpi']}px,21.5cqi);white-space:nowrap;font-weight:700;line-height:1.05;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:#fff}}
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
.sh{{display:flex;flex-wrap:wrap;align-items:baseline;column-gap:18px;row-gap:2px;margin-bottom:20px;border-bottom:1px solid var(--border);padding-bottom:10px}}
.sh-apoio{{flex-basis:100%;margin:0;font-size:{sz['small']}px;color:var(--ink2)}}
.sh-code{{display:inline-flex;align-items:center;gap:8px;font-family:{f_mono};font-size:{sz['mono_label']}px;color:var(--ink2);letter-spacing:.04em;text-transform:uppercase;white-space:nowrap}}
.sh-code .n{{width:9px;height:9px;border-radius:50%;border:2.5px solid var(--navy);background:var(--bg)}}
.sh h2{{font-family:{f_title};font-size:{sz['section']}px;font-weight:700;margin:0;color:var(--navy)}}
.grid{{display:grid;grid-template-columns:repeat(12,1fr);gap:20px}}

/* Moldura chanfrada de duas camadas (zero sombra) */
.card{{position:relative;background:var(--bg);padding:20px 22px 16px;display:flex;flex-direction:column;min-width:0;--b:var(--filete);--bw:1.5px}}
.card.focus{{--b:var(--crimson);--bw:2px}}
.card::before,.card::after{{content:"";position:absolute;inset:0;pointer-events:none;clip-path:polygon(var(--cut) 0,100% 0,100% calc(100% - var(--cut)),calc(100% - var(--cut)) 100%,0 100%,0 var(--cut))}}
.card::before{{background:var(--b);z-index:0}}
.card::after{{inset:var(--bw);background:var(--bg);z-index:0;clip-path:polygon(calc(var(--cut) - 1px) 0,100% 0,100% calc(100% - var(--cut) + 1px),calc(100% - var(--cut) + 1px) 100%,0 100%,0 calc(var(--cut) - 1px))}}
.card>*{{position:relative;z-index:1}}

.fhead{{display:flex;align-items:center;gap:10px;margin-bottom:8px}}
.fhead .code{{font-family:{f_mono};font-size:{sz['mono_label']}px;font-weight:600;color:var(--navy)}}
.card.focus .fhead .code{{color:var(--crimson)}}
.fhead .trace{{flex:1;height:1px;background:var(--filete)}}

.card h3{{font-family:{f_title};font-size:{sz['finding']}px;line-height:1.25;margin:0 0 4px;font-weight:700;color:var(--navy);text-wrap:balance}}
.card .q{{font-size:{sz['small']}px;color:var(--ink2);margin:0 0 8px}}
.card .texto{{font-size:14px;color:var(--ink);white-space:pre-line}}
.foot{{margin-top:auto;padding-top:10px;border-top:1px dashed var(--filete);display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}
.foot .nota-curta{{display:flex;gap:9px;align-items:baseline;font-size:13px;line-height:1.45;color:var(--ink2);flex:1 1 320px}}
.foot .nota-curta::before{{content:"";flex:0 0 auto;width:7px;height:7px;transform:rotate(45deg);border:2px solid var(--amber);background:var(--selo-e-bg)}}
.vistas{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 4px}}
.outros{{margin:10px 0 4px;border:1px solid var(--filete);background:var(--panel)}}
.outros>button{{all:unset;box-sizing:border-box;width:100%;cursor:pointer;padding:10px 14px;font-family:{f_mono};font-size:12.5px;color:var(--navy);display:flex;align-items:center;gap:10px;min-height:44px}}
.outros>button::before{{content:"+";display:inline-flex;flex:0 0 18px;height:18px;align-items:center;justify-content:center;border:1px solid var(--navy);font-weight:700}}
.outros>button[aria-expanded=true]::before{{content:"−"}}
.outros>button span{{color:var(--ink2)}}
.outros>button:focus-visible{{outline:2px solid var(--teal);outline-offset:2px}}
.outros .fechado{{height:0;overflow:hidden;visibility:hidden;padding:0}}
.outros-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:4px 22px;padding:4px 14px 12px;background:var(--bg)}}
.outros-grid h4{{margin:10px 0 0;font-family:{f_mono};font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--ink2);font-weight:500}}
.vista{{font-family:{f_mono};font-size:12px;min-height:30px;padding:4px 10px;border:1px solid var(--filete);background:var(--panel);color:var(--navy);cursor:pointer}}
.vista[aria-pressed='true']{{background:var(--navy);border-color:var(--navy);color:#fff}}
.vista:hover{{border-color:var(--navy)}}
.vista:focus-visible{{outline:2px solid var(--teal);outline-offset:2px}}
.btn-drawer{{border:1px solid var(--filete);background:var(--bg);color:var(--navy);padding:5px 12px;font-family:{f_body};font-size:13px;cursor:pointer;white-space:nowrap}}
.btn-drawer:hover{{border-color:var(--teal);color:var(--teal)}}
.btn-drawer:focus-visible,.sinal a:focus-visible,.hero .links a:focus-visible{{outline:2px solid var(--teal);outline-offset:2px}}
.card{{scroll-margin-top:72px}}

/* Chave de leitura: amostra visual + o que a marca significa (só as marcas presentes no gráfico) */
ul.chave{{list-style:none;margin:8px 0 2px;padding:0;display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12.5px;line-height:1.4;color:var(--ink2)}}
ul.chave li{{display:flex;align-items:center;gap:7px}}
.sw{{display:inline-block;flex:0 0 auto;width:16px;height:10px}}
.sw.bar{{background:var(--c)}}
.sw.ic{{width:22px;height:0;border-top:1.5px solid {t['secondary']}}}
.sw.hatch{{border:1px solid #9AA8B6;background:repeating-linear-gradient(-45deg,#fff,#fff 3px,#C9D3DD 3px,#C9D3DD 4.5px)}}
.sw.cinza{{background:#EEF1F4;border:1px solid #9AA8B6}}
.sw.seminfo{{background:{T['special']['sem_informacao']}}}
.sw.total{{width:0;height:14px;border-left:1.5px dotted var(--crimson)}}
.sw.trac{{width:22px;height:0;border-top:2px dashed #7A8A99}}
.sw.rampa{{width:34px;background:linear-gradient(to right,var(--c0),var(--c1))}}
svg.sw{{width:22px;height:12px}}

/* Quatro sinais da jornada: traçado de ECG com um batimento por achado (gramática da logo: pulso + nó) */
section.sinais{{background-color:var(--bg);
background-image:linear-gradient(to right,{ecg['minor_color']} 1px,transparent 1px),linear-gradient(to bottom,{ecg['minor_color']} 1px,transparent 1px),
linear-gradient(to right,{ecg['major_color']} 1px,transparent 1px),linear-gradient(to bottom,{ecg['major_color']} 1px,transparent 1px);
background-size:{ecg['minor_px']}px {ecg['minor_px']}px,{ecg['minor_px']}px {ecg['minor_px']}px,{ecg['major_px']}px {ecg['major_px']}px,{ecg['major_px']}px {ecg['major_px']}px;
padding:40px 0 44px;border-bottom:1px solid var(--filete)}}
.sinais-head{{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px}}
ul.sinais-chave{{margin:0 0 0 auto;flex-direction:column;align-items:flex-start;gap:4px}}
.pulse-wrap ul.chave{{margin:4px 0 4px}}
.sinais-head img{{height:56px;width:auto;flex:0 0 auto}}
.sinais-tag{{display:block;font-family:{f_mono};font-size:{sz['mono_label']}px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2)}}
.sinais-head h2{{font-family:{f_title};font-size:{sz['section']}px;line-height:1.2;margin:2px 0 0;color:var(--navy)}}
.sinais-ecg{{display:block;width:100%;height:auto;overflow:visible;margin:10px 0 0}}
ol.sinais-lista{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr)}}
.sinal{{padding:14px 18px 6px;border-top:2px solid var(--c);background:rgba(255,255,255,.88)}}
.sinal+.sinal{{border-left:1px solid var(--filete)}}
.sinal .etapa{{display:flex;align-items:center;gap:8px;font-family:{f_mono};font-size:{sz['mono_label']}px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--c)}}
.sinal .mini{{display:none;width:34px;height:17px;flex:0 0 auto}}
.sinal p{{margin:8px 0 10px;font-size:{sz['body']}px;line-height:1.5;color:var(--ink)}}
.sinal.foco p{{font-weight:500;color:var(--navy)}}
.sinal a{{font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--navy);text-decoration:none;border-bottom:1px solid var(--filete)}}
.sinal a:hover{{color:var(--teal);border-bottom-color:var(--teal)}}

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

/* Rodapé enxuto: fonte, privacidade e caminhos (o método completo fica na página "Sobre os dados") */
.ecg-fecho{{margin-top:64px}} .ecg-fecho svg{{display:block;width:100%;height:auto;margin-bottom:-2.5%;position:relative;z-index:1}} .ecg-fecho+footer{{margin-top:0}}
footer{{margin-top:72px;background:#E6EFF7;padding:30px 0 34px;font-size:13px;color:var(--ink2)}}
footer .frow{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:18px 40px;align-items:flex-start;margin-bottom:18px}}
footer p{{margin:0 0 6px;line-height:1.55;max-width:820px}}
footer .fref{{flex:1 1 520px;max-width:720px}}
footer .fkicker{{display:block;font-family:{f_mono};font-size:{sz['mono_label']}px;letter-spacing:.08em;text-transform:uppercase;color:var(--navy);margin-bottom:6px}}
footer .ref{{padding-left:1.6em;text-indent:-1.6em;color:var(--ink)}}
footer .ref a{{color:var(--navy)}}
footer .priv{{display:flex;gap:9px;align-items:center}}
footer .hatch-sw{{flex:0 0 auto;width:18px;height:12px;border:1px solid #9AA8B6;background:repeating-linear-gradient(-45deg,#fff,#fff 3px,#C9D3DD 3px,#C9D3DD 4.5px)}}
footer .fbtns{{display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
footer .fbtn{{display:inline-flex;align-items:center;gap:8px;padding:9px 16px;border-radius:999px;color:#fff;font-weight:600;font-size:13px;text-decoration:none;box-shadow:0 1px 2px rgba(12,45,82,.25);transition:transform .12s,box-shadow .12s}}
footer .fbtn:hover{{transform:translateY(-1px);box-shadow:0 3px 8px rgba(12,45,82,.3)}}
footer .fbtn:focus-visible{{outline:2px solid var(--crimson);outline-offset:2px}}
footer .fbtn::after{{content:"→";font-weight:700}}
footer .fbtn.b0{{background:var(--navy)}} footer .fbtn.b1{{background:#007A83}} footer .fbtn.b2{{background:#4F6275}}
.aviso{{margin-top:12px;font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--muted)}}
@media (max-width:900px){{.grid{{grid-template-columns:1fr}}.card{{grid-column:auto!important}}.kpis{{grid-template-columns:1fr 1fr}}.pulse-wrap{{padding:10px 8px 4px;overflow-x:auto}}.pulse-svg{{min-width:640px}}.hero h1{{font-size:28px}}.hero-top{{flex-direction:column-reverse}}.hero .logo img{{height:60px}}
.sinais-ecg{{display:none}}ul.sinais-chave{{margin:4px 0 0;flex-basis:100%}}ol.sinais-lista{{grid-template-columns:1fr;margin-top:14px}}.sinal+.sinal{{border-left:0}}.sinal .mini{{display:inline-block}}.sinais-head h2{{font-size:21px}}.sinais-head img{{height:44px}}}}
@media (max-width:520px){{.wrap{{padding:0 18px}}.kpis{{grid-template-columns:1fr}}.kpi .v{{font-size:34px}}.hero h1{{font-size:25px}}}}
@media print{{nav.stepper,.btn-drawer,.drawer-bg{{display:none}}.card{{break-inside:avoid}}.kpis-band{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
"""


def _titulo(t: str) -> str:
    # espaço inquebrável depois de "R$" para o valor não se separar da moeda na quebra de linha
    return html.escape(t.replace("[ACHADO A VALIDAR]", "").replace("[A VALIDAR]", "").strip()).replace("R$ ", "R$ ")


def _achados_locais(cfg) -> None:
    """Sobrepõe títulos/textos com outputs/achados.yaml, se existir (rascunho local, nunca versionado)."""
    if not ACHADOS_LOCAIS.exists():
        return
    loc = yaml.safe_load(ACHADOS_LOCAIS.read_text(encoding="utf-8")) or {}
    for p in cfg["paineis"]:
        if p["id"] in loc:
            p["texto" if p["grafico"] == "texto" else "titulo"] = loc[p["id"]]
    # insights: lista na mesma ordem do YAML; string substitui o texto, dict atualiza o item
    for item, novo in zip(cfg.get("insights") or [], loc.get("insights") or []):
        if isinstance(novo, dict):
            item.update(novo)
        else:
            item["texto"] = str(novo)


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
        cor_v = "#5F6F7F" if incompleto else "#0C2D52"
        marcas.append(f"<text x='{x:.1f}' y='{y - 13:.1f}' text-anchor='{anc}' class='pv' fill='{cor_v}'>{fmt(val)}</text>")
        rot = f"{yr} · incompleto" if incompleto else yr
        cor_a = "#5F6F7F" if incompleto else "#4A5B6C"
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
        <text x="0" y="58" class="ps">na coorte, cada</text>
        <text x="0" y="74" class="ps">uma contada 1 vez</text>
        <line x1="{X0 - 20}" y1="{Y_BASE}" x2="{X1 + 20}" y2="{Y_BASE}" stroke="#C9D3DD" stroke-width="1"/>
        {f'<polygon points="{area}" fill="url(#pulseArea)"/>' if area else ''}
        <polyline fill="none" stroke="url(#pulseGrad)" stroke-width="2.5" stroke-linejoin="round" points="{pts_solido}"/>
        {seg_parcial}{''.join(marcas)}
      </svg>
      <ul class="chave" aria-label="Como ler a linha">
        <li><svg class="sw" viewBox="0 0 22 12" aria-hidden="true"><circle cx="11" cy="6" r="4" fill="#FFFFFF" stroke="#00959F" stroke-width="2"/></svg><span>ano completo</span></li>
        <li><svg class="sw" viewBox="0 0 22 12" aria-hidden="true"><circle cx="11" cy="6" r="4.5" fill="#CF1F4A"/></svg><span>último ano completo</span></li>
        {"<li><span class='sw trac'></span><span>2025: últimos meses ainda incompletos</span></li>" if parcial else ""}
      </ul></div>"""


# Nome do grupo na tabela da gaveta: o leitor vê o nome, nunca o identificador da coluna.
ROT_ESTRATO = {"uf_res": "UF de residência", "regiao_res": "Região de residência", "faixa_aih": "Faixa etária",
               "subtipo": "Tipo de doença isquêmica", "ano": "Ano", "angio": "Angioplastia",
               "grupo": "Dose de atorvastatina", "total": "Total"}


# Nome da medida na tabela da gaveta, quando o gráfico alterna entre medidas.
ROT_MEDIDA = {**{k: v for k, v in ROT_METRICA.items()},
              "n_pacientes": "Pessoas na coorte", "n_aih": "Internações", "letalidade_aih": "Letalidade por internação",
              "prop_icp": "Internações com angioplastia (%)", "valor_mediano": "Valor faturado mediano da AIH (R$)",
              "valor_mediano_icp": "Valor faturado mediano da AIH, com e sem angioplastia (R$)",
              "condicao": "Condição registrada (%)", "polifarmacia": "Medicamentos no CEAF (%)"}


def _tabela(df: pd.DataFrame) -> str:
    """Tabela completa do gráfico (sem limite de linhas); coluna 'Medida' quando há mais de uma."""
    linhas = []
    varias = df["metrica"].nunique() > 1
    for _, r in df.iterrows():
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
        med = f"<td>{html.escape(ROT_MEDIDA.get(str(r['metrica']), str(r['metrica'])))}</td>" if varias else ""
        linhas.append(f"<tr>{med}<td>{html.escape(ROT_ESTRATO.get(str(r['estrato_1']), str(r['estrato_1'])))}</td><td>{html.escape(str(r['valor_1']))}</td>"
                      f"<td>{v2}</td><td{cls}>{est}</td><td{cls}>{ic}</td><td>{n}</td></tr>")
    return ("<table><thead><tr>" + ("<th>Medida</th>" if varias else "") + "<th>Grupo</th><th>Categoria</th><th>Série</th>"
            "<th>Estimativa</th><th>IC 95% / P25–P75</th><th>Denominador</th></tr></thead><tbody>"
            + "".join(linhas) + "</tbody></table>")


def _vistas(fig, pid: str, destino: dict) -> str:
    """Troca o menu SVG do Plotly (sem foco de teclado) por botões HTML acessíveis.

    Os argumentos de cada botão vão para `destino` (JSON no fim da página); o clique chama Plotly.update.
    """
    menus = fig.layout.updatemenus
    if not menus:
        return ""
    botoes = menus[0].buttons
    fid = f"fig_{pid}"
    destino[fid] = [list(b.args) for b in botoes]
    t = fig.layout.margin.t if fig.layout.margin and fig.layout.margin.t is not None else 48
    fig.layout.updatemenus = ()
    fig.update_layout(margin=dict(t=max(12, t - 32)))
    itens = "".join(
        f"<button type='button' class='vista' aria-pressed='{'true' if i == 0 else 'false'}' "
        f"aria-controls='{fid}' onclick=\"vista('{fid}',{i},this)\">{html.escape(b.label)}</button>"
        for i, b in enumerate(botoes))
    return f"<div class='vistas' role='group' aria-label='O que o gráfico mostra'>{itens}</div>"


def _sw_ponto(cor: str, vazado: bool = False) -> str:
    """Amostra 'ponto com traço' (estimativa e intervalo), como nos gráficos de pontos."""
    return (f"<svg class='sw' viewBox='0 0 22 12' aria-hidden='true'><line x1='1' y1='6' x2='21' y2='6' stroke='{cor}' stroke-width='1.8'/>"
            f"<circle cx='11' cy='6' r='4' fill='{'#FFFFFF' if vazado else cor}' stroke='{cor}' stroke-width='2'/></svg>")


def _chave(p: dict, df: pd.DataFrame, T: dict) -> str:
    """Chave de leitura do painel: explica, com amostra visual, as marcas que o gráfico usa.
    É derivada dos dados (só entra o que existe no painel); `legenda_texto` no YAML acrescenta um item."""
    g = p["grafico"]
    b, tx = T["brand"], T["text"]["light"]
    itens: list[tuple[str, str]] = []
    tipos = set(df["tipo"].dropna()) if "tipo" in df else set()
    tem_ic = "ic_inf" in df and df["ic_inf"].notna().any()
    if g == "funil_jornada" and p.get("etapas") == "internacoes":
        itens += [(f"<span class='sw bar' style='--c:{b['teal']}'></span>", "internações com angioplastia"),
                  (f"<span class='sw bar' style='--c:{T['sequential']['teal']['100']}'></span>", "internações sem angioplastia"),
                  ("", "no centro: total de internações da coorte")]
    elif g == "funil_jornada":
        itens += [(f"<span class='sw bar' style='--c:{b['navy']}'></span>", "pessoas da coorte"),
                  (f"<span class='sw bar' style='--c:{b['teal']}'></span>", "vivas após a 1ª angioplastia"),
                  (f"<span class='sw bar' style='--c:{b['crimson']}'></span>", "com clopidogrel registrado no CEAF")]
    elif g == "linha_ano":
        itens += [(_sw_ponto(tx["secondary"], vazado=True), "ano completo"),
                  ("<span class='sw trac'></span>", "2025: últimos meses ainda incompletos")]
    elif g == "pontos_ic" and "mediana" in tipos:
        itens.append((_sw_ponto(T["categorical"]["light"][2]), "ponto: mediana · traço: metade central das internações (P25–P75)"))
        if "proporcao" in tipos:
            itens.append(("<span class='sw ic'></span>", "em “Internações com UTI”, o traço é a faixa de incerteza (IC 95%)"))
    elif g == "empilhada_100":
        itens.append(("", "cada barra soma 100% das pessoas; a faixa de incerteza (IC 95%) aparece ao passar o mouse"))
    elif g == "mapa_uf":
        itens.append((f"<span class='sw rampa' style='--c0:{T['surface']['light']['border']};--c1:{tx['secondary']}'></span>",
                      "cor mais escura: valor mais alto (escala ao lado do mapa)"))
    elif tem_ic:
        itens.append(("<span class='sw ic'></span>", "traço: faixa de incerteza da estimativa (IC 95%)"))
    if g == "pontos_dim" and p.get("mapa_regiao"):
        itens.append((f"<span class='sw rampa' style='--c0:{T['sequential']['crimson']['200']};--c1:{T['sequential']['crimson']['800']}'></span>",
                      "vista Região: um mapa por região com dado; cor mais escura, proporção mais alta"))
    if g == "halteres":
        itens.append((f"<span class='sw bar' style='--c:{T['surface']['light']['border']}'></span>", "linha entre os pontos: distância entre as duas medidas"))
    if g == "pontos_dim" and "estrato_1" in df and (df["estrato_1"] == "Total").any():
        itens.append((_sw_ponto(b["navy"]), "ponto azul-escuro: total de todos os grupos"))
    if g == "barras_h" and "estrato_1" in df and (df["estrato_1"] == "Total").any():
        itens.append(("<span class='sw total'></span>", "linha pontilhada: total de todos os grupos"))
    if "valor_1" in df and (df["valor_1"] == "Sem informação").any():
        itens.append(("<span class='sw seminfo'></span>", "sem informação no registro"))
    if "suprimido" in df and df["suprimido"].any():
        sw = "<span class='sw cinza'></span>" if g == "mapa_uf" else "<span class='sw hatch'></span>"
        itens.append((sw, "n<10: menos de 10 pessoas, não mostrado para proteger a privacidade"))
    if p.get("legenda_texto"):
        itens.append(("", str(p["legenda_texto"])))
    if not itens:
        return ""
    lis = "".join(f"<li>{sw}<span>{html.escape(txt)}</span></li>" for sw, txt in itens)
    return f"<ul class='chave' aria-label='Como ler as marcas do gráfico'>{lis}</ul>"


def _pct2(v: float) -> str:
    return f"{100 * v:.2f}%".replace(".", ",")


def _pct_vis(v: float) -> str:
    """Percentual para texto visível: 1 casa; 2 casas abaixo de 10% (taxas baixas, como a letalidade)."""
    casas = 2 if abs(v) < 0.1 else 1
    return f"{100 * v:.{casas}f}%".replace(".", ",")


def _preencher(modelo: str, valores: dict) -> str:
    """Preenche {marcadores} do YAML com valores do CSV; se faltar algum, omite a frase inteira."""
    try:
        return modelo.format_map(valores)
    except (KeyError, ValueError):
        return ""


def _kpis(cfg) -> str:
    k = pd.read_csv(C.AGREG / "K_kpis.csv")
    brl = lambda x: _fmt(x, "R$")
    # valor mediano com e sem ICP (linhas valor_mediano_icp; valor_1 verdadeiro = com ICP)
    icp = {}
    for _, r in k[k["metrica"] == "valor_mediano_icp"].iterrows():
        if not r["suprimido"] and not pd.isna(r["estimativa"]):
            com = str(r["valor_1"]).strip().lower() in ("true", "1", "1.0", "sim")
            icp["icp_com" if com else "icp_sem"] = brl(r["estimativa"])
    cards = []
    for item in cfg["kpis"]:
        r = k[k["metrica"] == item["metrica"]].iloc[0]
        sup = bool(r["suprimido"]) or pd.isna(r["estimativa"])
        fv = _pct_vis if item["formato"] == "pct" else brl
        if sup:
            v = "n<10"
        elif item["formato"] == "inteiro":
            v = f"{int(r['estimativa']):,}".replace(",", ".")
        else:
            v = fv(r["estimativa"])
        valores = dict(icp)
        if not sup and not pd.isna(r["ic_inf"]):
            valores.update(ic_inf=fv(r["ic_inf"]), ic_sup=fv(r["ic_sup"]), p25=fv(r["ic_inf"]), p75=fv(r["ic_sup"]))
        ctx = _preencher(item.get("contexto", ""), valores)
        dica = _preencher(item.get("dica", ""), valores)
        cls = "kpi alert" if item["metrica"] == "letalidade_aih" else "kpi"
        tit = f" title='{html.escape(dica, quote=True)}' tabindex='0'" if dica else ""
        cards.append(f"<div class='{cls}'{tit}><div class='v'>{v.replace('R$ ', 'R$&nbsp;')}</div><div class='l'>{html.escape(item['rotulo'])}</div>"
                     f"<div class='c'>{html.escape(ctx).replace('R$ ', 'R$&nbsp;')}</div></div>")
    return "<section class='kpis-band'><div class='wrap'><div class='kpis'>" + "".join(cards) + "</div></div></section>"


def _mistura(c1: str, c2: str, t: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


_MINI_BATIDA = ("<svg class='mini' viewBox='0 0 40 20' aria-hidden='true'><path d='M0,12 L11,12 L14,15 L18,2 L22,18 "
                "L25,12 L40,12' fill='none' stroke='currentColor' stroke-width='2' stroke-linejoin='round'/></svg>")


def _batida_sw(cor: str, foco: bool = False) -> str:
    """Amostra de um batimento (QRS) para a legenda da faixa; o de foco leva o nó cheio."""
    no = (f"<circle cx='17' cy='3' r='2.6' fill='{cor}'/>" if foco
          else f"<circle cx='17' cy='3' r='2.4' fill='#FFFFFF' stroke='{cor}' stroke-width='1.5'/>")
    return (f"<svg class='sw' viewBox='0 0 34 20' style='width:34px;height:20px' aria-hidden='true'>"
            f"<path d='M0,13 L12,13 L14,16 L17,3 L20,18 L23,13 L34,13' fill='none' stroke='{cor}' stroke-width='2' "
            f"stroke-linejoin='round'/>{no}</svg>")


def _sinais(cfg, T) -> str:
    """Faixa 'Quatro sinais da jornada': traçado de ECG com um batimento por achado (pulso + nó da logo).
    O batimento do achado-foco é redesenhado em carmim, como um batimento destacado no monitor."""
    itens = cfg.get("insights") or []
    if not itens:
        return ""
    b, rip = T["brand"], T["cardio"]["node_ripple"]
    n, W, B = len(itens), 1100, 58
    col = W / n
    trilha, nos, cores = [f"M0,{B}"], [], []
    for i, it in enumerate(itens):
        cx = col * i + col / 2
        trilha.append(f"L{cx - 64:.1f},{B} Q{cx - 53:.1f},{B - 11} {cx - 42:.1f},{B} L{cx - 15:.1f},{B} L{cx - 10:.1f},{B + 7} "
                      f"L{cx - 2:.1f},{B - 44} L{cx + 6:.1f},{B + 16} L{cx + 12:.1f},{B} L{cx + 28:.1f},{B} "
                      f"Q{cx + 45:.1f},{B - 16} {cx + 62:.1f},{B}")
        foco = bool(it.get("foco"))
        cor = b["crimson"] if foco else _mistura(b["navy"], b["teal"], cx / W)
        cores.append(cor)
        px, py = cx - 2, B - 44
        if foco:
            nos.append(f"<path d='M{cx - 15:.1f},{B} L{cx - 10:.1f},{B + 7} L{px:.1f},{py} L{cx + 6:.1f},{B + 16} L{cx + 12:.1f},{B}' "
                       f"fill='none' stroke='{cor}' stroke-width='3' stroke-linejoin='round'/>"
                       f"<circle cx='{px:.1f}' cy='{py}' r='{rip['outer_r']}' fill='none' stroke='{cor}' "
                       f"stroke-width='{rip['stroke_width']}' opacity='{rip['opacity']}'/>"
                       f"<circle cx='{px:.1f}' cy='{py}' r='{rip['inner_r'] + 0.5}' fill='{cor}'/>")
        else:
            nos.append(f"<circle cx='{px:.1f}' cy='{py}' r='{rip['inner_r']}' fill='#FFFFFF' stroke='{cor}' stroke-width='2.5'/>")
    trilha.append(f"L{W},{B}")
    svg = (f"<svg class='sinais-ecg' viewBox='0 0 {W} 84' preserveAspectRatio='xMidYMid meet' aria-hidden='true'>"
           f"<defs><linearGradient id='sinaisGrad' x1='0%' y1='0%' x2='100%' y2='0%'>"
           f"<stop offset='0%' stop-color='{b['navy']}'/><stop offset='100%' stop-color='{b['teal']}'/></linearGradient></defs>"
           f"<path d='{' '.join(trilha)}' fill='none' stroke='url(#sinaisGrad)' stroke-width='2.5' stroke-linejoin='round'/>"
           f"{''.join(nos)}</svg>")
    lis = []
    for i, (it, cor) in enumerate(zip(itens, cores), 1):
        alvo = it.get("painel", "")
        link = f"<a href='#{html.escape(alvo)}'>Ver no painel {html.escape(alvo)} →</a>" if alvo else ""
        lis.append(f"<li class='sinal{' foco' if it.get('foco') else ''}' style='--c:{cor}'>"
                   f"<span class='etapa'>{_MINI_BATIDA}{i:02d} · {html.escape(it.get('etapa', ''))}</span>"
                   f"<p>{_titulo(it.get('texto', ''))}</p>{link}</li>")
    return (f"<section class='sinais' aria-labelledby='sinais-h'><div class='wrap'>"
            f"<div class='sinais-head'><img src='{_png_b64(C.SIMBOLO)}' alt=''>"
            f"<div><span class='sinais-tag'>Principais achados</span>"
            f"<h2 id='sinais-h'>Quatro sinais da jornada, da internação aos 12 meses</h2></div>"
            f"<ul class='chave sinais-chave' aria-label='Como ler o traçado'>"
            f"<li>{_batida_sw(b['teal'])}<span>cada batimento: um achado, na ordem da jornada</span></li>"
            f"<li>{_batida_sw(b['crimson'], foco=True)}<span>batimento em carmim: achado em destaque</span></li></ul></div>"
            f"{svg}<ol class='sinais-lista'>{''.join(lis)}</ol></div></section>")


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


def traco_ecg(classe: str) -> str:
    """Traçado de ECG de `design/divisor_ecg.svg` (o mesmo do README), embutido e decorativo."""
    svg = (C.RAIZ / "design" / "divisor_ecg.svg").read_text(encoding="utf-8")
    svg = svg.replace(' width="880" height="56"', '', 1).replace(
        'role="img" aria-label="Traçado de eletrocardiograma"', 'aria-hidden="true" focusable="false"')
    return f'<div class="{classe}">{svg.strip()}</div>'


def _rodape(gerado: str, aviso_rodape: str, links: list[tuple[str, str]] | None = None) -> str:
    """Rodapé enxuto. PICOT, estimadores e diretrizes de relato ficam na página "Sobre os dados"."""
    # Botões nas cores dos atalhos do README: navy, teal escurecido (contraste AA com texto branco), ardósia
    fbtns = ("<nav class='fbtns' aria-label='Mais sobre o estudo'>"
             + "".join(f"<a class='fbtn b{i % 3}' href='{h}'>{html.escape(r)}</a>" for i, (r, h) in enumerate(links))
             + "</nav>") if links else ""
    return f"""{traco_ecg("wrap ecg-fecho")}<footer><div class="wrap">
<div class="frow"><div class="fref"><span class="fkicker">Fonte dos dados · Base Nexus Cardiometabólico (SUS, 2022–2025)</span>
<p class="ref">Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Nexus: a deterministic linkage framework for constructing longitudinal real-world data in Brazil's public health system. <em>Pharmacoepidemiol Drug Saf</em>. 2026;35:e70391. <a href="https://doi.org/10.1002/pds.70391">doi:10.1002/pds.70391</a></p>
</div>{fbtns}</div>
<p class="priv"><span class="hatch-sw" aria-hidden="true"></span>Grupos com menos de 10 pessoas aparecem hachurados, com "n&lt;10", e não são mostrados, para proteger a privacidade. Esta página tem só dados agregados.</p>
<p class="aviso">{html.escape(aviso_rodape)} Versão {C.VERSAO} · gerado em {gerado}.</p></div></footer>"""


def _stepper() -> str:
    itens = []
    for i, (rot, alvo, cls) in enumerate(MACRO_STEPPER):
        if i > 0:
            itens.append("<span class='seg'></span>")
        itens.append(f"<a href='#{alvo}' class='step {cls}' data-sec='{alvo}'><span class='node'></span>{html.escape(rot)}</a>")
    return f"<nav class='stepper' aria-label='Trajetória clínica'><div class='wrap stepper-inner'>{''.join(itens)}</div></nav>"


def construir(saida: Path | None = None, links: list[tuple[str, str]] | None = None,
              aviso: str | None = None, noindex: bool = False,
              links_rodape: list[tuple[str, str]] | None = None) -> str:
    """Gera o HTML. Para o site público: `saida` (arquivo), `links` [(rótulo, href)] no cabeçalho,
    `links_rodape` no rodapé, `aviso` (faixa de status no topo) e `noindex` (pede aos buscadores que não indexem)."""
    cfg = yaml.safe_load(C.DASH_CFG.read_text(encoding="utf-8"))
    _achados_locais(cfg)
    T = json.loads(C.TOKENS.read_text(encoding="utf-8"))
    C.DASH_OUT.mkdir(parents=True, exist_ok=True)
    meta = cfg["meta"]
    secoes_html, drawer_data, vistas_data = [], {}, {}
    for sec in cfg["secoes"]:
        cards = []
        for p in [x for x in cfg["paineis"] if x["secao"] == sec["id"]]:
            larg = int(p.get("largura", 6))
            if p["grafico"] == "texto":
                cards.append(_card_texto(p, larg))
                continue
            df = nomes_legiveis(pd.read_csv(C.AGREG / p["tabela"]))
            if p.get("so_serie"):
                df = df[df["valor_2"] == p["so_serie"]]
            fig = TIPOS[p["grafico"]](df, p, T)
            vistas = _vistas(fig, p["id"], vistas_data)
            div = pio.to_html(fig, full_html=False, include_plotlyjs=False, config=PLOTLY_CFG, div_id=f"fig_{p['id']}")
            if p.get("outros_fatores"):
                minis = "".join(
                    f"<div><h4>{html.escape(nome)}</h4>"
                    + pio.to_html(f, full_html=False, include_plotlyjs=False, config=PLOTLY_CFG, div_id=f"fig_{p['id']}_o{i}")
                    + "</div>" for i, (nome, f) in enumerate(outros_fatores(df, p, T)))
                nomes = " · ".join(DIM_CHAVE.get(x, x) for x in p["outros_fatores"])
                gid = f"outros_{p['id']}"
                div += (f"<div class='outros'><button type='button' aria-expanded='false' aria-controls='{gid}' onclick='outros(this)'>"
                        f"Outros fatores <span>{html.escape(nomes)}</span></button>"
                        f"<div class='outros-grid' data-fechar='1' id='{gid}'>{minis}</div></div>")
            focus_cls = " focus" if p["id"] in ("P4", "P6") else ""
            dados = df[df["metrica"] == p["metrica"]] if p.get("metrica") else df
            if p.get("filtro_metrica"):
                dados = dados[dados["metrica"].isin(p["filtro_metrica"])]
            drawer_data[p["id"]] = {
                "titulo": _titulo(p["titulo"]),
                "nota": p.get("nota", ""),
                "limitacao": p.get("limitacao", ""),
                "tabela": _tabela(dados),
            }
            # chave de leitura: só as marcas que aparecem nos estados do gráfico (métricas e cortes do menu)
            dchave = dados
            if p.get("filtro_dimensao") and p["grafico"] in ("barras_h", "barras_agrupadas", "pontos_dim", "halteres", "empilhada_100"):
                dims = [DIM_CHAVE.get(x, x) for x in list(p["filtro_dimensao"]) + list(p.get("outros_fatores", []))]
                dchave = dchave[dchave["estrato_1"].isin(dims + ["Total"])]
            chave = _chave(p, dchave, T)
            # rodapé do cartão: só a ressalva que muda a leitura; o resto vai para a gaveta "Como ler"
            ressalva = p.get("limitacao", "")
            nota_curta = f"<span class='nota-curta'>{html.escape(ressalva)}</span>" if ressalva else "<span></span>"
            cards.append(
                f"<div class='card{focus_cls}' style='grid-column:span {larg}' id='{p['id']}'>"
                f"<div class='fhead'><span class='code'>{p['id']}</span><span class='trace'></span></div>"
                f"<h3>{_titulo(p['titulo'])}</h3><p class='q'>{html.escape(p.get('pergunta', ''))}</p>{vistas}{div}{chave}"
                f"<div class='foot'>{nota_curta}"
                f"<button class='btn-drawer' aria-haspopup='dialog' onclick=\"openDrawer('{p['id']}', this)\">Como ler este gráfico</button></div></div>")
        num, _, rot = sec["titulo"].partition(" · ")
        apoio = f"<p class='sh-apoio'>{html.escape(sec['apoio'])}</p>" if sec.get("apoio") else ""
        secoes_html.append(
            f"<section class='sec' id='{sec['id']}'><div class='wrap'>"
            f"<div class='sh'><span class='sh-code'><span class='n'></span>{html.escape(num)}</span>"
            f"<h2>{html.escape(rot or sec['titulo'])}</h2>{apoio}</div>"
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
{f"<p class='pergunta'><span>Pergunta do estudo</span>{html.escape(meta['pergunta'])}</p>" if meta.get('pergunta') else ''}
<p class="sub">{html.escape(meta['subtitulo'])}</p>{links_html}</div><div class="logo"><img src="{_png_b64(C.LOGO)}" alt="Logo CardioNexus"></div></div>{_pulso_svg()}</div></header>
{_kpis(cfg)}
{_sinais(cfg, T)}
{_stepper()}
<main>{''.join(secoes_html)}</main>
<div class="drawer-bg" id="drawerBg" onclick="if(event.target===this)closeDrawer()">
  <div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="drTitle">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <span class="mono" id="drCode" style="font-size:11px;color:var(--teal);">COMO LER</span>
      <button class="btn-drawer" id="drClose" onclick="closeDrawer()">Fechar (Esc)</button>
    </div>
    <h3 id="drTitle"></h3>
    <div class="dr-meta"><div class="dr-b" id="drNotaB"><span class="mono">QUEM ESTÁ AQUI E COMO LER</span><p id="drNota"></p></div>
    <div class="dr-b lim" id="drLimB"><span class="mono">CUIDADO AO INTERPRETAR</span><p id="drLim"></p></div></div>
    <span class="mono dr-t">TABELA DO GRÁFICO · GRUPOS COM MENOS DE 10 PESSOAS HACHURADOS (n&lt;10)</span>
    <div id="drTable"></div>
  </div>
</div>
<script>
var DR_DATA={json.dumps(drawer_data, ensure_ascii=False)};
var drOrigem=null;
function openDrawer(id,btn){{var d=DR_DATA[id];if(!d)return;drOrigem=btn||document.activeElement;
document.getElementById('drCode').textContent=id+' · COMO LER ESTE GRÁFICO';
document.getElementById('drTitle').textContent=d.titulo;
['Nota','Lim'].forEach(function(k){{var v=k==='Nota'?d.nota:d.limitacao;document.getElementById('dr'+k).textContent=v||'';document.getElementById('dr'+k+'B').style.display=v?'':'none';}});
document.getElementById('drTable').innerHTML=d.tabela;document.getElementById('drawerBg').classList.add('open');
document.getElementById('drClose').focus();}}
function closeDrawer(){{var bg=document.getElementById('drawerBg');if(!bg.classList.contains('open'))return;
bg.classList.remove('open');if(drOrigem&&drOrigem.focus)drOrigem.focus();}}
document.addEventListener('keydown',function(e){{var bg=document.getElementById('drawerBg');if(!bg.classList.contains('open'))return;
if(e.key==='Escape'){{closeDrawer();return;}}
if(e.key==='Tab'){{var f=document.getElementById('drawer').querySelectorAll('button,a[href],[tabindex]:not([tabindex="-1"])');
if(!f.length)return;var a=f[0],z=f[f.length-1];
if(e.shiftKey&&document.activeElement===a){{e.preventDefault();z.focus();}}else if(!e.shiftKey&&document.activeElement===z){{e.preventDefault();a.focus();}}}}}});
var VISTAS={json.dumps(vistas_data, ensure_ascii=False, cls=PlotlyJSONEncoder)};
function vista(id,i,btn){{var a=VISTAS[id][i];Plotly.update(id,a[0],a[1]||{{}});
btn.parentNode.querySelectorAll('button').forEach(function(b){{b.setAttribute('aria-pressed',b===btn?'true':'false');}});}}
// Celular: rótulos longos do eixo de categorias quebram em linhas curtas, para o gráfico não encolher.
function quebrar(t,n){{var ps=t.replace(/<br>/g,' ').split(' '),ls=[],l='';ps.forEach(function(p){{if(l&&(l+' '+p).length>n){{ls.push(l);l=p;}}else l=l?l+' '+p:p;}});if(l)ls.push(l);return ls.join('<br>');}}
function ajustarRotulos(){{document.querySelectorAll('.js-plotly-plot').forEach(function(gd){{
var ya=gd._fullLayout&&gd._fullLayout.yaxis;if(!ya||ya.type!=='category'||!window.Plotly)return;
var estreito=gd.getBoundingClientRect().width<460;
if(estreito&&!gd._rotCurto){{var cats=[];gd.data.forEach(function(t){{(t.y||[]).forEach(function(c){{if(c!=null&&cats.indexOf(c)<0)cats.push(c);}});}});
var W=gd.getBoundingClientRect().width,txt=cats.map(function(c){{return quebrar(String(c),W<360?11:16);}}),linhas=Math.max.apply(null,txt.map(function(t){{return t.split('<br>').length;}}));
var porTraco=Math.max.apply(null,gd.data.map(function(t){{return (t.y||[]).length;}})),fl=gd._fullLayout;
var alt=Math.max(fl.height,porTraco*(linhas*14+14)+fl.margin.t+fl.margin.b+48);
gd._rotCurto=true;gd._altOriginal=fl.height;gd._altCss=gd.style.height;gd._altPai=gd.parentElement.style.height;gd.style.height=alt+'px';gd.parentElement.style.height=alt+'px';
var mud={{'yaxis.tickmode':'array','yaxis.tickvals':cats,'yaxis.ticktext':txt,height:alt}};
var me=gd.layout.meta;if(me&&me.x_estreito){{gd._xOriginal=gd.layout.xaxis.range.slice();mud['xaxis.range']=[0,me.x_estreito];}}
Plotly.relayout(gd,mud);}}
else if(!estreito&&gd._rotCurto){{gd._rotCurto=false;gd.style.height=gd._altCss;gd.parentElement.style.height=gd._altPai;var vol={{'yaxis.tickmode':'auto','yaxis.tickvals':null,'yaxis.ticktext':null,height:gd._altOriginal}};if(gd._xOriginal)vol['xaxis.range']=gd._xOriginal;Plotly.relayout(gd,vol);}}
}});}}
window.addEventListener('load',function(){{setTimeout(ajustarRotulos,50);}});
// a caixa nasce aberta (o Plotly mede a largura certa) e fecha logo após o carregamento
window.addEventListener('load',function(){{document.querySelectorAll('[data-fechar]').forEach(function(g){{g.classList.add('fechado');}});}});
function outros(btn){{var g=document.getElementById(btn.getAttribute('aria-controls')),ab=btn.getAttribute('aria-expanded')!=='true';btn.setAttribute('aria-expanded',ab?'true':'false');g.classList.toggle('fechado',!ab);if(ab)g.querySelectorAll('.js-plotly-plot').forEach(function(x){{Plotly.Plots.resize(x);}});}}
var tRot;window.addEventListener('resize',function(){{clearTimeout(tRot);tRot=setTimeout(ajustarRotulos,200);}});
(function(){{var links=document.querySelectorAll('nav.stepper a');var obs=new IntersectionObserver(function(es){{
es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('ativo',a.dataset.sec===e.target.id)}})}}}})}},
{{rootMargin:'-40% 0px -55% 0px'}});document.querySelectorAll('section.sec').forEach(function(s){{obs.observe(s)}});}})();
</script>
{_rodape(gerado, T['footer'], links_rodape)}
</body></html>"""
    saida = Path(saida) if saida else C.DASH_OUT / "cardionexus_dashboard.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(doc, encoding="utf-8")
    return str(saida)


if __name__ == "__main__":
    print(construir())
