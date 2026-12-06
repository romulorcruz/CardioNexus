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
    f_body = ", ".join(f"'{x}'" if " " in x else x for x in ty["family"])
    f_title = ", ".join(f"'{x}'" if " " in x else x for x in ty["title_family"])
    f_mono = ", ".join(f"'{x}'" if " " in x else x for x in ty["mono_family"])
    return f"""
:root{{--bg:{s['bg']};--panel:{s['panel']};--border:{s['border']};--filete:{s['filete']};--ink:{t['primary']};--ink2:{t['secondary']};
--muted:{t['muted']};--navy:{b['navy']};--teal:{b['teal']};--crimson:{b['crimson']};--amber:{T['categorical']['light'][1]};
--selo-n-bg:{s['selo_nucleo_bg']};--selo-n-fg:{s['selo_nucleo_fg']};--selo-e-bg:{s['selo_exp_bg']};--selo-e-fg:{s['selo_exp_fg']};--aviso-borda:{s['aviso_borda']};}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:{f_body};font-size:{sz['body']}px;line-height:1.5}}
.wrap{{max-width:1280px;margin:0 auto;padding:0 28px}}
header.hero{{background:var(--navy);color:#fff;padding:40px 0 28px;border-bottom:3px solid var(--crimson)}}
.hero .tag{{display:inline-block;font-family:{f_mono};font-size:{sz['mono_label']}px;letter-spacing:.08em;text-transform:uppercase;color:{T['sequential']['teal']['200']};margin-bottom:10px}}
.hero h1{{font-family:{f_title};font-size:{sz['display_hero'] * 0.72:.0f}px;line-height:1.2;margin:0 0 10px;font-weight:700;max-width:980px;letter-spacing:-.015em;text-wrap:balance}}
.hero-top{{display:flex;gap:28px;align-items:flex-start;justify-content:space-between}}
.hero .logo{{flex:0 0 auto;background:var(--bg);padding:10px 14px;clip-path:polygon({ch['padrao']}px 0,100% 0,100% calc(100% - {ch['padrao']}px),calc(100% - {ch['padrao']}px) 100%,0 100%,0 {ch['padrao']}px)}}
.hero .logo img{{display:block;height:92px;width:auto}}
.hero p.sub{{margin:0;color:var(--panel);font-size:{sz['small']}px}}
.picot{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-top:22px}}
.picot div{{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);padding:10px 12px;font-size:12.5px;color:var(--bg)}}
.picot b{{display:block;font-family:{f_mono};font-size:{sz['mono_label']}px;color:#fff;margin-bottom:2px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:-26px;position:relative}}
.insights{{margin-top:16px;background:var(--panel);border:1px solid var(--filete);padding:14px 18px}}
.insights h2{{font-family:{f_mono};font-size:{sz['mono_label']}px;letter-spacing:.08em;text-transform:uppercase;color:var(--teal);margin:0 0 10px;font-weight:600}}
.insights-grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}}
.insight{{background:var(--bg);border:1px solid var(--filete);border-left:3px solid var(--teal);padding:10px 12px;font-size:{sz['small']}px;line-height:1.4;color:var(--ink)}}
.kpi{{background:var(--bg);padding:16px 18px;clip-path:polygon({ch['padrao']}px 0,100% 0,100% calc(100% - {ch['padrao']}px),calc(100% - {ch['padrao']}px) 100%,0 100%,0 {ch['padrao']}px);filter:drop-shadow(0 0 1px var(--filete))}}
.kpi .v{{font-family:{f_title};font-size:{sz['kpi'] * 0.8:.0f}px;font-weight:700;color:var(--navy);letter-spacing:-.01em;font-variant-numeric:tabular-nums}}
.kpi .l{{font-size:{sz['small']}px;color:var(--ink2)}}
.kpi .c{{font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--muted);margin-top:2px;font-variant-numeric:tabular-nums;min-height:18px}}
nav.secoes{{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--filete);margin-top:22px}}
nav.secoes .wrap{{display:flex;gap:4px;overflow-x:auto;padding-top:8px;padding-bottom:8px}}
nav.secoes a{{white-space:nowrap;font-size:13px;color:var(--ink2);text-decoration:none;padding:6px 12px 6px 6px;display:flex;align-items:center;gap:6px}}
nav.secoes a .n{{display:inline-grid;place-items:center;width:20px;height:20px;font-family:{f_mono};background:var(--panel);color:var(--navy);font-size:11px;font-weight:600}}
nav.secoes a:hover{{background:var(--panel);color:var(--navy)}}
nav.secoes a.ativo{{background:var(--selo-n-bg);color:var(--selo-n-fg);font-weight:600}}
nav.secoes a.ativo .n{{background:var(--teal);color:#fff}}
section.sec{{padding:28px 0 6px}}
section.sec>h2{{font-family:{f_title};font-size:{sz['section'] * 0.72:.0f}px;letter-spacing:.04em;text-transform:uppercase;color:var(--teal);margin:0 0 14px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(12,1fr);gap:18px}}
.card{{background:var(--bg);padding:18px 18px 12px;display:flex;flex-direction:column;min-width:0;clip-path:polygon({ch['padrao']}px 0,100% 0,100% calc(100% - {ch['padrao']}px),calc(100% - {ch['padrao']}px) 100%,0 100%,0 {ch['padrao']}px);filter:drop-shadow(0 0 1px var(--filete))}}
.card.exp{{border-top:3px solid var(--amber)}}
.selo{{align-self:flex-start;font-family:{f_mono};font-size:{sz['mono_note']}px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;padding:3px 10px;margin-bottom:8px;clip-path:polygon({ch['selo']}px 0,100% 0,100% calc(100% - {ch['selo']}px),calc(100% - {ch['selo']}px) 100%,0 100%,0 {ch['selo']}px)}}
.selo.nucleo{{background:var(--selo-n-bg);color:var(--selo-n-fg)}}
.selo.exploratorio{{background:var(--selo-e-bg);color:var(--selo-e-fg)}}
.card h3{{font-family:{f_title};font-size:{sz['chart_title']}px;line-height:1.3;margin:0 0 4px;font-weight:700;color:var(--navy);text-wrap:balance}}
.card .q{{font-size:{sz['small']}px;color:var(--ink2);margin:0 0 6px}}
.card .nota{{font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--ink2);margin:6px 0 4px}}
.card details{{margin-top:auto;padding-top:8px;font-size:{sz['mono_label']}px}}
.card summary{{cursor:pointer;color:var(--teal);font-weight:600;font-family:{f_mono}}}
.card table{{width:100%;border-collapse:collapse;margin-top:6px;font-family:{f_mono};font-size:{sz['mono_note']}px}}
.card th,.card td{{text-align:left;padding:4px 6px;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums}}
.card th{{color:var(--ink2);font-weight:600}}
.card .texto{{font-size:14px;color:var(--ink);white-space:pre-line}}
footer{{margin-top:36px;background:var(--panel);border-top:1px solid var(--filete);padding:24px 0 36px;font-family:{f_mono};font-size:{sz['mono_note']}px;color:var(--ink2)}}
footer h4{{font-family:{f_title};margin:0 0 6px;font-size:13px;color:var(--navy)}}
footer .cols{{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
.aviso{{margin-top:16px;font-size:{sz['mono_note']}px;color:var(--muted)}}
@media (max-width:900px){{.grid{{grid-template-columns:1fr}}.card{{grid-column:auto!important}}.picot,.kpis,.insights-grid,footer .cols{{grid-template-columns:1fr 1fr}}.hero h1{{font-size:24px}}.hero-top{{flex-direction:column-reverse}}.hero .logo img{{height:64px}}}}
.aviso-topo{{background:var(--selo-e-bg);color:var(--selo-e-fg);font-size:13px;text-align:center;padding:8px 16px;border-bottom:1px solid var(--aviso-borda)}}
.hero .links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}
.hero .links a{{color:#fff;text-decoration:none;font-family:{f_mono};font-size:{sz['mono_label']}px;border:1px solid rgba(255,255,255,.35);padding:5px 12px}}
.hero .links a:hover{{background:rgba(255,255,255,.12)}}
@media print{{nav.secoes{{display:none}}.card{{break-inside:avoid}}header.hero{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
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
    if "insights" in loc:
        cfg["insights"] = loc["insights"]


def _png_b64(caminho) -> str:
    return "data:image/png;base64," + base64.b64encode(Path(caminho).read_bytes()).decode()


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
        linhas.append(f"<tr><td>{html.escape(str(r['estrato_1']))}</td><td>{html.escape(str(r['valor_1']))}</td>"
                      f"<td>{v2}</td><td>{est}</td><td>{ic}</td><td>{n}</td></tr>")
    return ("<table><thead><tr><th>Estrato</th><th>Categoria</th><th>Série</th>"
            "<th>Estimativa</th><th>IC 95% / P25–P75</th><th>Denominador</th></tr></thead><tbody>"
            + "".join(linhas) + "</tbody></table>")


def _detalhes(p: dict, dados: pd.DataFrame) -> str:
    met = " ".join(html.escape(p[k]) for k in ("nota", "limitacao") if p.get(k))
    return (f"<details><summary>Método e dados</summary>"
            + (f"<p class='nota'>{met}</p>" if met else "") + _tabela(dados) + "</details>")


def _pct2(v: float) -> str:
    return f"{100 * v:.2f}%".replace(".", ",")


def _kpis(cfg, T) -> str:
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
        cards.append(f"<div class='kpi'><div class='v'>{v}</div><div class='l'>{html.escape(item['rotulo'])}</div>"
                     f"<div class='c'>{html.escape(ctx)}</div></div>")
    return "<div class='wrap'><div class='kpis'>" + "".join(cards) + "</div></div>"


def _insights(cfg: dict) -> str:
    itens = cfg.get("insights") or []
    if not itens:
        return ""
    cards = "".join(f"<div class='insight'>{_titulo(x)}</div>" for x in itens)
    return f"<section class='wrap'><div class='insights'><h2>Principais insights</h2><div class='insights-grid'>{cards}</div></div></section>"


def construir(saida: Path | None = None, links: list[tuple[str, str]] | None = None,
              aviso: str | None = None, noindex: bool = False) -> str:
    """Gera o HTML. Para o site público: `saida` (arquivo), `links` [(rótulo, href)] no cabeçalho,
    `aviso` (faixa de status no topo) e `noindex` (pede aos buscadores que não indexem)."""
    cfg = yaml.safe_load(C.DASH_CFG.read_text(encoding="utf-8"))
    _achados_locais(cfg)
    T = json.loads(C.TOKENS.read_text(encoding="utf-8"))
    C.DASH_OUT.mkdir(parents=True, exist_ok=True)
    meta = cfg["meta"]
    secoes_html, nav = [], []
    for sec in cfg["secoes"]:
        cards = []
        for p in [x for x in cfg["paineis"] if x["secao"] == sec["id"]]:
            larg = int(p.get("largura", 6))
            if p["grafico"] == "texto":
                cards.append(f"<div class='card' style='grid-column:span {larg}'><h3>{_titulo(p['titulo'])}</h3>"
                             f"<div class='texto'>{_titulo(p.get('texto', ''))}</div></div>")
                continue
            df = pd.read_csv(C.AGREG / p["tabela"])
            fig = TIPOS[p["grafico"]](df, p, T)
            div = pio.to_html(fig, full_html=False, include_plotlyjs=False, config=PLOTLY_CFG, div_id=f"fig_{p['id']}")
            selo = p.get("selo", "núcleo")
            cls = "exploratorio" if selo.startswith("explor") else "nucleo"
            dados = df[df["metrica"] == p["metrica"]] if p.get("metrica") else df
            cards.append(
                f"<div class='card {'exp' if cls == 'exploratorio' else ''}' style='grid-column:span {larg}' id='{p['id']}'>"
                f"<span class='selo {cls}'>{html.escape(selo)}</span>"
                f"<h3>{_titulo(p['titulo'])}</h3><p class='q'>{html.escape(p.get('pergunta', ''))}</p>{div}"
                f"{_detalhes(p, dados)}</div>")
        secoes_html.append(f"<section class='sec' id='{sec['id']}'><div class='wrap'><h2>{html.escape(sec['titulo'])}</h2>"
                           f"<div class='grid'>{''.join(cards)}</div></div></section>")
        num, _, rot = sec["titulo"].partition(" · ")
        nav.append(f"<a href='#{sec['id']}' data-sec='{sec['id']}'><span class='n'>{html.escape(num)}</span>"
                   f"{html.escape(sec.get('curto', rot))}</a>")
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
<p class="sub">{html.escape(meta['subtitulo'])}</p></div><div class="logo"><img src="{_png_b64(C.LOGO)}" alt="Logo CardioNexus"></div></div>{links_html}<div class="picot">{picot}</div></div></header>
{_kpis(cfg, T)}
{_insights(cfg)}
<nav class="secoes"><div class="wrap">{''.join(nav)}</div></nav>
{''.join(secoes_html)}
<script>
(function(){{var links=document.querySelectorAll('nav.secoes a');var obs=new IntersectionObserver(function(es){{
es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('ativo',a.dataset.sec===e.target.id)}})}}}})}},
{{rootMargin:'-45% 0px -50% 0px'}});document.querySelectorAll('section.sec').forEach(function(s){{obs.observe(s)}});}})();
</script>
<footer><div class="wrap"><div class="cols">
<div><h4>Método</h4>Estudo descritivo na coorte Nexus Cardiometabólico (linkage determinístico SIH–SIA, DATASUS). Internações deduplicadas por AIH; letalidade padronizada pelo método direto (faixa etária × sexo); IC 95% de Wilson (proporções) e Poisson exato (taxas).</div>
<div><h4>Proteção de dados</h4>Apenas dados agregados. Células com numerador, denominador ou complemento &lt; 10 suprimidas, com supressão complementar. Nenhum dado individual neste arquivo.</div>
<div><h4>Fontes e relato</h4>Base Nexus Cardiometabólico (Oliveira et al., <em>Pharmacoepidemiology and Drug Safety</em>, 2026; doi:10.1002/pds.70391). Relato estruturado segundo as diretrizes RECORD e RECORD-PE. Atualizado em {gerado}.</div>
</div><p class="aviso">{html.escape(T['footer'])}</p></div></footer>
</body></html>"""
    saida = Path(saida) if saida else C.DASH_OUT / "cardionexus_dashboard.html"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(doc, encoding="utf-8")
    return str(saida)


if __name__ == "__main__":
    print(construir())
