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
    ("01 Admissão", "panorama", ""),
    ("02 Perfil & Território", "quem", ""),
    ("03 Desfecho", "desfecho", "alert"),
    ("04 Pós-Alta & CEAF", "acesso", "exp"),
    ("05 Leitura SUS", "sus", ""),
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
.pulse-wrap{{margin:26px 0 6px;position:relative}}
.pulse-svg{{width:100%;height:72px;display:block;overflow:visible}}
.pulse-tip{{position:absolute;top:-10px;right:0;font-family:{f_mono};font-size:11px;color:var(--ink2);background:var(--bg);border:1px solid var(--filete);padding:3px 8px}}

/* Faixa escura marinho de ancoragem para os 4 Sinais Vitais (KPIs em trilha) */
.kpis-band{{background:var(--navy);color:#fff;padding:30px 0 32px;border-bottom:3px solid var(--crimson)}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:28px}}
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
.drawer .meta-txt{{font-size:13px;color:var(--ink2);margin:6px 0 14px}}
.drawer table{{width:100%;border-collapse:collapse;font-family:{f_mono};font-size:{sz['mono_note']}px}}
.drawer th,.drawer td{{text-align:left;padding:5px 6px;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums}}
.drawer th{{color:var(--ink2);font-weight:600}}
.hatch-cell{{background:repeating-linear-gradient(-45deg,#fff,#fff 3px,#E3E8EE 3px,#E3E8EE 5px);color:var(--muted);font-weight:600}}

footer{{margin-top:72px;background:var(--panel);border-top:1px solid var(--filete);padding:28px 0 36px;font-size:12.5px;color:var(--ink2)}}
footer h4{{font-family:{f_title};margin:0 0 6px;font-size:13px;color:var(--navy)}}
footer .cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
.picot-foot{{margin-top:18px;padding-top:14px;border-top:1px dashed var(--filete);font-family:{f_mono};font-size:{sz['mono_note']}px;display:grid;grid-template-columns:repeat(5,1fr);gap:12px}}
.picot-foot b{{color:var(--navy);display:block}}
.aviso{{margin-top:16px;font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--muted)}}
@media (max-width:900px){{.grid{{grid-template-columns:1fr}}.card{{grid-column:auto!important}}.kpis,.picot-foot,footer .cols{{grid-template-columns:1fr 1fr}}.hero h1{{font-size:28px}}.hero-top{{flex-direction:column-reverse}}.hero .logo img{{height:60px}}}}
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
    vmin, vmax = min(vals), max(vals)
    span = max(vmax - vmin, 1.0)
    xs = [70 + i * (980 / max(len(anos) - 1, 1)) for i in range(len(anos))]
    ys = [56 - ((v - vmin) / span) * 40 for v in vals]
    pts_solido = " ".join(f"{xs[i]:.1f},{ys[i]:.1f}" for i in range(max(len(anos) - 1, 1)))
    nodes = []
    for i, (yr, val, x, y) in enumerate(zip(anos, vals, xs, ys)):
        lbl = f"{yr}{' (parcial)' if yr == '2025' else ''} · {int(round(val)):,} AIH".replace(",", ".")
        if i == len(anos) - 2:
            nodes.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='10' fill='none' stroke='#CF1F4A' stroke-width='1.5' opacity='0.35'/>")
            nodes.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5' fill='#CF1F4A' class='pnode' data-lbl='{html.escape(lbl)}'/>")
        else:
            dash = " stroke-dasharray='2,2'" if yr == "2025" else ""
            nodes.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='4.5' fill='#FFFFFF' stroke='#00959F' stroke-width='2.5'{dash} class='pnode' data-lbl='{html.escape(lbl)}'/>")
    cal = "M 12 50 L 24 50 L 24 22 L 42 22 L 42 50 L 56 50"
    seg_2025 = (f"<line x1='{xs[-2]:.1f}' y1='{ys[-2]:.1f}' x2='{xs[-1]:.1f}' y2='{ys[-1]:.1f}' "
                f"stroke='#CF1F4A' stroke-width='2.5' stroke-dasharray='5,5' opacity='0.5'/>") if len(anos) >= 2 else ""
    return f"""<div class="pulse-wrap">
      <div class="pulse-tip" id="pulseTip">Série real (2022–2025) · passe o mouse nos nós</div>
      <svg class="pulse-svg" viewBox="0 0 1100 72" aria-label="Pulso da série anual da coorte">
        <defs><linearGradient id="pulseGrad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#0C2D52"/><stop offset="60%" stop-color="#00959F"/><stop offset="100%" stop-color="#CF1F4A"/>
        </linearGradient></defs>
        <path d="{cal}" fill="none" stroke="#0C2D52" stroke-width="1.5"/>
        <text x="12" y="66" class="mono" font-size="10" fill="#7A8A99">CAL · AIH/ANO</text>
        <polyline fill="none" stroke="url(#pulseGrad)" stroke-width="2.5" points="{pts_solido}"/>
        {seg_2025}{''.join(nodes)}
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
                cards.append(f"<div class='card' style='grid-column:span {larg}' id='{p['id']}'>"
                             f"<div class='fhead'><span class='code'>{p['id']}</span><span class='trace'></span></div>"
                             f"<h3>{_titulo(p['titulo'])}</h3><div class='texto'>{_titulo(p.get('texto', ''))}</div></div>")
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
        secoes_html.append(
            f"<section class='sec' id='{sec['id']}'><div class='wrap'>"
            f"<div class='sh'><span class='sh-code'><span class='n'></span>{html.escape(num)}</span>"
            f"<h2>{html.escape(rot or sec['titulo'])}</h2></div>"
            f"<div class='grid'>{''.join(cards)}</div></div></section>")
    picot = "".join(f"<div><b>{k}</b>{html.escape(v)}</div>" for k, v in meta["picot"].items())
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
    <p class="meta-txt" id="drMeta"></p>
    <div id="drTable"></div>
  </div>
</div>
<script>
var DR_DATA={json.dumps(drawer_data, ensure_ascii=False)};
function openDrawer(id){{var d=DR_DATA[id];if(!d)return;document.getElementById('drCode').textContent=id+' · DADOS AGREGADOS';
document.getElementById('drTitle').textContent=d.titulo;document.getElementById('drMeta').textContent=[d.nota,d.limitacao].filter(Boolean).join(' · ');
document.getElementById('drTable').innerHTML=d.tabela;document.getElementById('drawerBg').classList.add('open');}}
function closeDrawer(){{document.getElementById('drawerBg').classList.remove('open');}}
document.addEventListener('keydown',function(e){{if(e.key==='Escape')closeDrawer();}});
document.querySelectorAll('.pnode').forEach(function(el){{el.addEventListener('mouseenter',function(){{var t=document.getElementById('pulseTip');if(t)t.textContent=el.dataset.lbl;}});}});
(function(){{var links=document.querySelectorAll('nav.stepper a');var obs=new IntersectionObserver(function(es){{
es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('ativo',a.dataset.sec===e.target.id)}})}}}})}},
{{rootMargin:'-40% 0px -55% 0px'}});document.querySelectorAll('section.sec').forEach(function(s){{obs.observe(s)}});}})();
</script>
<footer><div class="wrap"><div class="cols">
<div><h4>Método</h4>Estudo descritivo na coorte Nexus Cardiometabólico (linkage determinístico SIH–SIA, DATASUS). Internações deduplicadas por AIH; letalidade padronizada pelo método direto (faixa etária × sexo); IC 95% de Wilson (proporções) e Poisson exato (taxas).</div>
<div><h4>Proteção de dados</h4>Apenas dados agregados. Células com numerador, denominador ou complemento &lt; 10 suprimidas, com supressão complementar. Nenhum dado individual neste arquivo.</div>
<div><h4>Fontes e relato</h4>Base Nexus Cardiometabólico (Oliveira et al., <em>Pharmacoepidemiology and Drug Safety</em>, 2026; doi:10.1002/pds.70391). Relato estruturado segundo as diretrizes RECORD e RECORD-PE. Atualizado em {gerado}.</div>
</div><div class="picot-foot">{picot}</div><p class="aviso">{html.escape(T['footer'])}</p></div></footer>
</body></html>"""
    saida = Path(saida) if saida else C.DASH_OUT / "cardionexus_dashboard.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(doc, encoding="utf-8")
    return str(saida)


if __name__ == "__main__":
    print(construir())
