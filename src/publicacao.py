"""Camada 5 — Site público do estudo (GitHub Pages, branch gh-pages).

Monta em outputs/site/ um site estático e autocontido com:
  index.html      dashboard interativo
  narrativa.html  narrativa de uma página (outputs/entregas/B_retrato/documento_entrega_B.md)
  metodo.html     plano analítico (wiki/supporting_info/SI_11_Plano_Analitico_Rota_A.md)
  dados.html      tabelas agregadas pós-supressão para download (dados/*.csv)

Só sai daqui o que passa pelas travas: supressão verificada em todo CSV, dashboard validado contra
os agregados e varredura do site sem caminhos locais nem e-mails. Nenhum dado individual,
nenhum código e nenhum PDF vão para o site; o resto do repositório continua privado.

Modos:
  preliminar (padrão)  faixa "resultados preliminares" no topo e noindex para buscadores
  final                exige que outputs/achados.yaml não exista (frases já validadas em paineis.yaml)
"""
from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

import markdown
import pandas as pd
import yaml

from src import config as C
from src.dashboard.build import construir
from src.dashboard.validar import main as validar_dashboard
from src.disclosure.supressao import verificar

SITE = C.OUT / "site"
SI11 = C.RAIZ / "wiki" / "supporting_info" / "SI_11_Plano_Analitico_Rota_A.md"
NARRATIVA = C.OUT / "entregas" / "B_retrato" / "documento_entrega_B.md"
BRANCH = "gh-pages"
AVISO_PRELIMINAR = ("Resultados preliminares, em validação. "
                    "Dados agregados com supressão de células com n < 10.")
LINKS = [("Dashboard", "index.html"), ("Narrativa", "narrativa.html"),
         ("Método", "metodo.html"), ("Dados agregados", "dados.html")]

DESCRICAO_CSV = {
    "K_kpis": "Indicadores do cabeçalho (pacientes, AIH, letalidade, valor mediano)",
    "D1_volume_ano": "Internações por ano e subtipo (P1)",
    "D1_valor_permanencia": "Valor faturado, permanência e UTI por subtipo (P1b)",
    "H3_perfil": "Perfil por faixa etária, sexo e raça/cor (P2)",
    "H3_morbidade": "Multimorbidade e polifarmácia no CEAF (P2b)",
    "H9_uf": "Indicadores por UF de residência (P3)",
    "H9_deslocamento": "Internação fora do município ou da UF (P3b)",
    "H9_fluxo": "Fluxo região de residência → região do hospital",
    "D2_letalidade_regiao": "Letalidade bruta e padronizada por região (P4)",
    "D2_letalidade_indice": "Letalidade na internação-índice por região",
    "D2_letalidade_perfil": "Letalidade por faixa etária e sexo (P4b)",
    "H9_apac": "APAC de clopidogrel e atorvastatina em até 3 meses após a alta (P5)",
    "H8_icp": "Angioplastia sem APAC de clopidogrel (P6)",
    "H8_persistencia": "Cascata de persistência de clopidogrel pós-ICP aos 3, 6 e 12 meses (P6b)",
    "H8_deslocamento": "Lacuna de clopidogrel pós-ICP em 3 meses por deslocamento intermunicipal (P6c)",
}


# ------------------------------------------------------------------ travas
def checar(modo: str) -> list[str]:
    erros = []
    for f in sorted(C.AGREG.glob("*.csv")):
        e = verificar(pd.read_csv(f))
        erros += [f"{f.name}: {x}" for x in e]
    if validar_dashboard():
        erros.append("validação do dashboard falhou (ver saída acima)")
    if modo == "final" and (C.OUT / "achados.yaml").exists():
        erros.append("modo final: outputs/achados.yaml ainda existe; mova as frases validadas para dashboard/paineis.yaml")
    if not NARRATIVA.exists():
        erros.append("outputs/entregas/B_retrato/documento_entrega_B.md não encontrado")
    return erros


PADROES_PROIBIDOS = [(r"[A-Za-z]:\\\\?Users", "caminho local do Windows"),
                     (r"/Users/|/home/", "caminho local"),
                     (r"[\w.+-]+@[A-Za-z][\w-]*\.[A-Za-z]{2,}\b", "endereço de e-mail")]


def varrer(site: Path) -> list[str]:
    erros = []
    for f in site.rglob("*"):
        if f.suffix not in (".html", ".csv", ".txt"):
            continue
        txt = f.read_text(encoding="utf-8", errors="ignore")
        txt = re.sub(r"data:[a-z/+-]+;base64,[A-Za-z0-9+/=]+", "", txt)  # fontes/imagens embutidas
        txt = re.sub(r"<script>.*?</script>\s*</head>", "</head>", txt, flags=re.S)  # biblioteca Plotly no <head> (licenças de terceiros)
        for padrao, rotulo in PADROES_PROIBIDOS:
            m = re.search(padrao, txt)
            if m and "noreply@anthropic" not in m.group(0):
                erros.append(f"{f.relative_to(site)}: {rotulo} ({m.group(0)[:40]})")
    return erros


# ------------------------------------------------------------------ páginas
def _pagina(titulo: str, corpo: str, aviso: str | None, noindex: bool) -> str:
    import json as _json
    T = _json.loads(C.TOKENS.read_text(encoding="utf-8"))
    sf, tx, br, ty = T["surface"]["light"], T["text"]["light"], T["brand"], T["typography"]
    f_body = ", ".join(ty["family"])
    f_title = ", ".join(ty["title_family"])
    f_mono = ", ".join(ty["mono_family"])
    nav = "".join(f"<a href='{h}'>{html.escape(r)}</a>" for r, h in LINKS)
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{'<meta name="robots" content="noindex,nofollow">' if noindex else ''}
<title>{html.escape(titulo)} · CardioNexus</title>
<style>
body{{margin:0;font-family:{f_body};color:{tx['primary']};background:{sf['panel']};line-height:1.6;font-size:{ty['size_px_dashboard']['body']}px}}
.aviso-topo{{background:{sf['selo_exp_bg']};color:{sf['selo_exp_fg']};font-size:13px;text-align:center;padding:8px 16px;border-bottom:1px solid {sf['aviso_borda']}}}
header{{background:{br['navy']};color:#fff;padding:14px 0;border-bottom:3px solid {br['crimson']}}}
header .w,main{{max-width:880px;margin:0 auto;padding:0 24px}}
header .w{{display:flex;gap:18px;align-items:center;flex-wrap:wrap}}
header b{{font-family:{f_title};font-size:15px;margin-right:auto}}
header a{{color:{sf['panel']};text-decoration:none;font-size:13.5px}} header a:hover{{color:#fff}}
main{{background:{sf['bg']};margin:24px auto 40px;padding:28px 36px;border:1px solid {sf['filete']}}}
h1,h2,h3{{font-family:{f_title};color:{br['navy']}}}
h1{{font-size:24px;line-height:1.25}} h2{{font-size:18px;margin-top:28px}} h3{{font-size:15.5px}}
table{{border-collapse:collapse;width:100%;font-family:{f_mono};font-size:13px;margin:10px 0}}
th,td{{border-bottom:1px solid {sf['border']};padding:6px 8px;text-align:left;vertical-align:top}} th{{background:{sf['panel']}}}
code{{font-family:{f_mono};background:{sf['panel']};padding:1px 5px;font-size:.9em}}
blockquote{{margin:12px 0;padding:8px 14px;border-left:3px solid {br['teal']};background:{sf['selo_nucleo_bg']};color:{tx['primary']}}}
a{{color:{sf['selo_nucleo_fg']}}} footer{{text-align:center;font-family:{f_mono};font-size:{ty['size_px_dashboard']['mono_note']}px;color:{tx['muted']};padding-bottom:32px}}
</style></head><body>
{f"<div class='aviso-topo'>{html.escape(aviso)}</div>" if aviso else ''}
<header><div class="w"><b>CardioNexus</b>{nav}</div></header>
<main>{corpo}</main>
<footer>CardioNexus · Romulo Cruz · Study-a-thon RWE Brasil 2026 · Apenas dados agregados, células com n &lt; 10 suprimidas.</footer>
</body></html>"""


def _md(texto: str) -> str:
    texto = re.sub(r"^---\n.*?\n---\n", "", texto, flags=re.S)           # frontmatter
    texto = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", texto)        # [[alvo|rótulo]]
    texto = re.sub(r"\[\[([^\]]+)\]\]", r"\1", texto)                   # [[alvo]]
    return markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])


def _dados(destino: Path) -> str:
    (destino / "dados").mkdir(parents=True, exist_ok=True)
    linhas = []
    # Publica só as tabelas do dashboard (paineis.yaml + KPIs) e as descritas em DESCRICAO_CSV;
    # sobras de camadas arquivadas (ex.: X_ceaf, X_dose) não vão para o site.
    cfg = yaml.safe_load(C.DASH_CFG.read_text(encoding="utf-8"))
    usadas = ({p["tabela"] for p in cfg["paineis"] if p.get("tabela")} | {"K_kpis.csv"}
              | {f"{k}.csv" for k in DESCRICAO_CSV})
    for f in sorted(f for f in C.AGREG.glob("*.csv") if f.name in usadas):
        shutil.copy2(f, destino / "dados" / f.name)
        n = len(pd.read_csv(f))
        desc = DESCRICAO_CSV.get(f.stem, "")
        linhas.append(f"<tr><td><a href='dados/{f.name}' download>{f.name}</a></td><td>{html.escape(desc)}</td><td>{n}</td></tr>")
    return ("<h1>Dados agregados</h1><p>Tabelas que alimentam o dashboard, já com supressão primária e complementar "
            "(numerador, denominador ou complemento &lt; 10). Colunas: <code>painel, metrica, estrato_1, valor_1, estrato_2, "
            "valor_2, numerador, denominador, estimativa, ic_inf, ic_sup, unidade, suprimido, nota</code>. "
            "Proporções com IC 95% de Wilson; taxas com IC exato de Poisson; medianas com P25–P75.</p>"
            "<table><thead><tr><th>Arquivo</th><th>Conteúdo</th><th>Linhas</th></tr></thead><tbody>"
            + "".join(linhas) + "</tbody></table>")


def montar(modo: str = "preliminar") -> Path:
    aviso = AVISO_PRELIMINAR if modo == "preliminar" else None
    noindex = modo == "preliminar"
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    construir(saida=SITE / "index.html", links=LINKS[1:], aviso=aviso, noindex=noindex)
    (SITE / "narrativa.html").write_text(_pagina("Narrativa", _md(NARRATIVA.read_text(encoding="utf-8")), aviso, noindex), encoding="utf-8")
    (SITE / "metodo.html").write_text(_pagina("Método", _md(SI11.read_text(encoding="utf-8")), aviso, noindex), encoding="utf-8")
    (SITE / "dados.html").write_text(_pagina("Dados agregados", _dados(SITE), aviso, noindex), encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    poster_src = C.OUT / "poster"
    if poster_src.exists():
        shutil.copytree(poster_src, SITE / "poster", dirs_exist_ok=True)
    if noindex:
        (SITE / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    return SITE


# ------------------------------------------------------------------ publicação
def _git(*args, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def publicar(site: Path, modo: str) -> str:
    """Envia outputs/site/ para a branch gh-pages do origin (histórico próprio, só arquivos do site)."""
    remoto = _git("remote", "get-url", "origin", cwd=C.RAIZ)
    nome = _git("config", "user.name", cwd=C.RAIZ)
    email = _git("config", "user.email", cwd=C.RAIZ)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(site, tmp, dirs_exist_ok=True)
        _git("init", "-q", "-b", BRANCH, cwd=tmp)
        _git("-c", f"user.name={nome}", "-c", f"user.email={email}", "add", "-A", cwd=tmp)
        msg = f"Site CardioNexus ({modo}) — {datetime.now():%d/%m/%Y %H:%M}"
        _git("-c", f"user.name={nome}", "-c", f"user.email={email}", "commit", "-q", "-m", msg, cwd=tmp)
        subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                        "push", "-q", "--force", remoto, f"{BRANCH}:{BRANCH}"], cwd=tmp, check=True)
    return msg


def ativar_pages() -> str:
    repo = re.sub(r"^.*github\.com[:/]|\.git$", "", _git("remote", "get-url", "origin", cwd=C.RAIZ))
    r = subprocess.run(["gh", "api", f"repos/{repo}/pages"], capture_output=True, text=True)
    if r.returncode != 0:
        subprocess.run(["gh", "api", "-X", "POST", f"repos/{repo}/pages", "-f", f"source[branch]={BRANCH}",
                        "-f", "source[path]=/"], check=True, capture_output=True, text=True)
    url = subprocess.run(["gh", "api", f"repos/{repo}/pages", "--jq", ".html_url"], capture_output=True, text=True).stdout.strip()
    return url
