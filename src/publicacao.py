"""Camada 5 — Site público do estudo (GitHub Pages, branch gh-pages).

Monta em outputs/site/ um site estático e autocontido com:
  index.html      dashboard interativo
  narrativa.html  narrativa de uma página (outputs/narrativa.md)
  metodo.html     plano analítico (docs/METODO.md)
  dados.html      tabelas agregadas pós-supressão para download (dados/*.csv)

Só sai daqui o que passa pelas travas: supressão verificada em todo CSV, dashboard validado contra
os agregados e varredura do site sem caminhos locais nem e-mails. Nenhum dado individual,
nenhum código e nenhum PDF vão para o site; o resto do repositório continua privado.

Modos:
  preliminar (padrão)  noindex para buscadores (sem faixa de aviso no topo)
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
SI11 = C.RAIZ / "docs" / "METODO.md"
NARRATIVA = C.OUT / "narrativa.md"
BRANCH = "gh-pages"
AVISO_PRELIMINAR = ("Resultados preliminares, em validação. "
                    "Dados agregados com supressão de células com n < 10.")
LINKS = [("Dashboard", "index.html"), ("Narrativa", "narrativa.html"),
         ("Sobre os dados", "metodo.html"), ("Dados agregados", "dados.html")]
# Dashboard: o hero convida à história e às tabelas; o método fica no rodapé
LINKS_HERO = [("Ler a história · 2 min", "narrativa.html"), ("Baixar tabelas", "dados.html")]
LINKS_RODAPE = [("Narrativa", "narrativa.html"), ("Sobre os dados", "metodo.html"), ("Tabelas", "dados.html")]

DESCRICAO_CSV = {
    "K_kpis": "Indicadores gerais da coorte (pacientes, internações, letalidade e valor faturado mediano)",
    "D1_volume_ano": "Volume anual de internações por subtipo de doença isquêmica (2022–2025)",
    "D1_valor_permanencia": "Valor faturado da AIH, tempo de permanência e uso de UTI por subtipo",
    "H3_perfil": "Perfil demográfico dos pacientes por faixa etária, sexo e raça/cor",
    "H3_morbidade": "Multimorbidade registrada e polifarmácia especializada no CEAF",
    "H9_uf": "Indicadores hospitalares por unidade federativa (UF) de residência",
    "H9_deslocamento": "Proporção de internações fora do município ou da UF de residência",
    "H9_fluxo": "Fluxo entre região de residência e região do hospital",
    "D2_letalidade_regiao": "Letalidade intra-hospitalar bruta e padronizada por região",
    "D2_letalidade_indice": "Letalidade na internação-índice por região",
    "D2_letalidade_perfil": "Letalidade intra-hospitalar por faixa etária e sexo",
    "H9_apac": "Registro de clopidogrel e atorvastatina no CEAF em até 3 meses após a alta",
    "H8_icp": "Pacientes sem registro de clopidogrel no CEAF em 3 meses após angioplastia",
    "H8_persistencia": "Persistência de registro de clopidogrel pós-angioplastia aos 3, 6 e 12 meses",
    "H8_deslocamento": "Lacuna de clopidogrel pós-angioplastia em 3 meses segundo deslocamento intermunicipal",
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
        erros.append("outputs/narrativa.md não encontrado")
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
<footer>CardioNexus · Romulo Cruz · Study-a-thon RWE Brasil 2026 · Apenas dados agregados, células com n &lt; 10 suprimidas.<br>Versão {C.VERSAO} · gerado em {datetime.now():%d/%m/%Y %H:%M}</footer>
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
    return (
        "<h1>Dados agregados</h1>"
        "<p>Tabelas agregadas que alimentam o dashboard, já com supressão primária e complementar "
        "(numerador, denominador ou complemento menor que 10). Proporções usam intervalo de confiança "
        "de 95% (IC 95%) de Wilson; valores e tempos de permanência usam mediana e intervalo interquartil (P25–P75).</p>"
        "<h2>Como ler os arquivos</h2>"
        "<ul>"
        "<li><code>estrato_1</code>, <code>valor_1</code>, <code>estrato_2</code>, <code>valor_2</code>: variáveis de estratificação e suas categorias (por exemplo, região, sexo ou faixa etária).</li>"
        "<li><code>numerador</code> e <code>denominador</code>: contagens observadas em cada estrato (vazios quando a célula foi suprimida).</li>"
        "<li><code>estimativa</code>, <code>ic_inf</code>, <code>ic_sup</code> e <code>unidade</code>: medida resumida (proporção, mediana ou contagem), limites do intervalo e unidade.</li>"
        "<li><code>suprimido</code> e <code>nota</code>: indicam se a célula foi ocultada por regra de privacidade (<code>n &lt; 10</code> ou supressão complementar) e observações metodológicas.</li>"
        "</ul>"
        "<h2>Tabelas disponíveis</h2>"
        "<table><thead><tr><th>Arquivo</th><th>Conteúdo</th><th>Linhas</th></tr></thead><tbody>"
        + "".join(linhas) + "</tbody></table>"
    )


def _narrativa() -> str:
    return """<h1>Doença Isquêmica do Coração no SUS: Carga Hospitalar e Desigualdades Assistenciais (2022–2025)</h1>
<p><em>Romulo Cruz · 07/12/2026</em></p>

<h2>Pergunta e método</h2>
<p>O Sistema de Informações Hospitalares (SIH/SUS) e o Sistema de Informações Ambulatoriais (SIA/SUS), analisados isoladamente, não mostram o percurso do paciente após a alta. Como se distribuem carga hospitalar, letalidade e acesso pós-alta entre adultos com doença isquêmica do coração (CID-10: I20–I25) no Sistema Único de Saúde (SUS) entre 2022 e 2025?</p>
<p>O estudo descreve 125.805 pacientes e 100.851 internações da coorte Nexus Cardiometabólico, construída por vinculação determinística (<em>linkage</em>) entre SIH/SUS e SIA/SUS. A letalidade intra-hospitalar foi padronizada por faixa etária e sexo; proporções têm intervalo de confiança de 95% (IC 95%) de Wilson. O acesso pós-alta avalia sobreviventes da primeira internação aguda e pós-angioplastia coronariana — Intervenção Coronariana Percutânea (ICP) — em marcos de 3, 6 e 12 meses. Células com <code>n &lt; 10</code> receberam supressão primária e complementar. Os detalhes técnicos estão na página de <a href="metodo.html">Método</a> e as tabelas em <a href="dados.html">Dados agregados</a>.</p>

<h2>Achados</h2>
<h3>Carga hospitalar e perfil da coorte</h3>
<ul>
<li>Entre 2022 e 2024, as internações por angina e infarto (doença isquêmica aguda) subiram de 20.994 para 24.575, e as por doença isquêmica crônica do coração passaram de 2.212 para 3.722; a queda em 2025 reflete meses incompletos na origem.</li>
<li>Das 100.851 Autorizações de Internação Hospitalar (AIHs), 45,34% (45.727) envolveram ICP, com valor faturado mediano de R$ 5.943,43 (IQR R$ 5.039,10–7.880,18) contra R$ 1.841,12 (IQR R$ 679,98–11.149,76) nas internações sem ICP.</li>
<li>A coorte é majoritariamente masculina (57,3%), com 35,5% dos pacientes entre 60 e 69 anos.</li>
</ul>

<h3>Letalidade intra-hospitalar e deslocamento</h3>
<ul>
<li>A letalidade intra-hospitalar bruta foi de 1,55% (IC 95% 1,48%–1,63%). <strong>Nota de interpretação:</strong> como a entrada na coorte exige dois registros do mesmo grupo com 3 meses ou mais de intervalo, quem morre no primeiro evento sem registro anterior fica fora, reduzindo a letalidade observada.</li>
<li>Após padronização por idade e sexo, a letalidade foi de 2,38% no Norte (IC 95% 1,76%–2,99%) e 1,37% no Sul (IC 95% 1,23%–1,52%), chegando a 3,9% em mulheres de 80 anos ou mais. Entre as unidades federativas (UF), a letalidade bruta variou de 0,7% (ES) a 3,9% (TO, 11 óbitos).</li>
<li>Em 36,1% das internações (36.430 / 100.824), o paciente foi atendido fora do município de residência, chegando a 45,2% no Nordeste.</li>
</ul>

<h3>Acesso e persistência de clopidogrel pós-alta</h3>
<ul>
<li>Após a alta da primeira internação aguda, 18,4% tiveram Autorização de Procedimento de Alto Custo (APAC) de clopidogrel no Componente Especializado da Assistência Farmacêutica (CEAF) em até 3 meses (24,6% no Sudeste e 4,3% no Nordeste).</li>
<li>Na subcoorte de 32.208 sobreviventes pós-ICP, 78,0% (25.114; IC 95% 77,5%–78,4%) não tinham registro de clopidogrel no CEAF em 3 meses — resultado mantido nas análises de sensibilidade com alta até maio de 2025 (78,0%) e exclusão de usuários prevalentes (78,9%).</li>
<li>A lacuna variou fortemente por região: 71,0% no Sudeste, 81,8% no Sul e 98,3% no Nordeste (apenas 37 de 2.185 pacientes). Norte e Centro-Oeste foram suprimidos por privacidade (complemento menor que 10 no Norte e supressão complementar no Centro-Oeste).</li>
<li>Por estrato, a ausência de registro foi maior após ICP eletiva/outras (80,5%) do que após ICP primária (67,2%); maior entre pardos (82,8%) e pretos (80,5%) do que entre brancos (74,6%); maior em mulheres (80,3%) do que em homens (76,6%); e crescente com a idade (73,7% entre 18–49 anos vs. 81,2% entre 70–79 anos).</li>
<li>A lacuna foi alta tanto entre atendidos no próprio município (77,09%) quanto entre quem se deslocou para outro município (79,27%), indicando déficit sistêmico de registro no CEAF.</li>
<li>Na persistência em marcos sucessivos pós-ICP (denominadores aninhados por elegibilidade temporal), a proporção com APAC de clopidogrel caiu de 22,03% aos 3 meses (7.094 / 32.208) para 20,60% aos 6 meses (6.290 / 30.540) e 9,78% aos 12 meses (2.569 / 26.277), refletindo também o término programado de 6 meses em ICP eletiva (vs. 12 meses na síndrome coronariana aguda).</li>
</ul>

<h2>Implicações para o SUS</h2>
<ul>
<li><strong>Para os pacientes:</strong> mais de um terço interna fora do município e quatro em cada cinco saem da angioplastia sem registro de clopidogrel no CEAF, expondo fragilidade na transição ambulatorial.</li>
<li><strong>Para os serviços:</strong> a maior letalidade no Norte e entre idosos orienta a linha de cuidado de urgência e a capacidade regional, além da necessidade de assegurar prescrição e orientação de acesso já na alta hospitalar.</li>
<li><strong>Para o SUS:</strong> monitorar a prevenção secundária exige integrar os registros do CEAF, da Atenção Básica e do Farmácia Popular.</li>
</ul>

<h2>Limites e próximos passos</h2>
<ul>
<li><strong>Registro não equivale a adesão:</strong> a APAC mede dispensação no CEAF, não uso efetivo, e não captura Atenção Básica (Componente Básico da Assistência Farmacêutica — CBAF), Farmácia Popular ou rede privada; além disso, o elenco e o fluxo do CEAF variam por UF.</li>
<li><strong>Coorte não populacional:</strong> a base vinculada concentra-se no Sudeste e na alta complexidade e exclui CEPs com mais de 2.500 pessoas; os volumes valem para a coorte e os últimos meses de 2025 são incompletos.</li>
<li><strong>Desfechos e variáveis ausentes:</strong> o óbito observado é exclusivamente intra-hospitalar (sem vinculação ao Sistema de Informações sobre Mortalidade — SIM); o valor faturado reflete a Tabela de Procedimentos do SUS (SIGTAP), não o custo hospitalar real; faltam dados do Cadastro Nacional de Estabelecimentos de Saúde (CNES), exames, tabagismo, escores de risco, genótipo e epigenética; raça/cor tem preenchimento variável e os ICs por AIH assumem independência entre internações.</li>
<li><strong>Próximos passos:</strong> vincular a coorte ao SIM, ao CBAF e ao Farmácia Popular; mapear elencos estaduais do CEAF; e investigar, como hipótese, variantes em <code>CYP2C19</code> na resposta ao clopidogrel, já que ticagrelor e prasugrel não constam na base de APAC.</li>
</ul>"""


def _metodo() -> str:
    return """<h1>Nota Metodológica</h1>
<p><em>Romulo Cruz · Estudo descritivo em dados de mundo real (SUS, 2022–2025)</em></p>

<h2>1. Pergunta de pesquisa (PICOT)</h2>
<p>Entre adultos do SUS que sobreviveram à alta depois de uma angioplastia coronariana, a ausência de APAC de clopidogrel no CEAF nos 3 meses seguintes difere entre regiões de residência e entre grupos de raça/cor, sexo, idade e tipo de angioplastia?</p>
<ul>
<li><strong>P (população):</strong> adultos (18 anos ou mais) da coorte Nexus Cardiometabólico com doença isquêmica do coração (CID-10 I20–I25), vivos na alta de uma internação com angioplastia coronariana entre 2022 e agosto de 2025.</li>
<li><strong>I (exposição):</strong> residir no Nordeste, Sul, Norte ou Centro-Oeste; secundariamente, ser pardo ou preto, mulher, ter 70 anos ou mais e ter feito angioplastia eletiva.</li>
<li><strong>C (comparação):</strong> residir no Sudeste, região com maior registro no CEAF; secundariamente, brancos, homens, 18–49 anos e angioplastia primária.</li>
<li><strong>O (desfecho):</strong> nenhuma APAC de clopidogrel no CEAF nos 3 meses após a alta.</li>
<li><strong>T (tempo):</strong> 3 meses após a alta, com seguimento até dezembro de 2025 (sensibilidade: alta até maio de 2025, seguimento até setembro de 2025).</li>
</ul>
<p>O estudo é estritamente descritivo: as diferenças observadas entre grupos não devem ser interpretadas como efeito causal.</p>

<h2>2. Fonte de dados e definição da coorte</h2>
<p><strong>Fonte.</strong> A coorte Nexus Cardiometabólico, cedida a partir de bases públicas do DATASUS, vincula de forma determinística o Sistema de Informações Hospitalares (SIH/SUS) e o Sistema de Informações Ambulatoriais (SIA/SUS — procedimentos ambulatoriais e APAC de medicamentos do CEAF) no nível do paciente, de 2022 a 2025 (Oliveira et al., 2026). Nenhum dado identifica pessoas.</p>
<p><strong>Coorte geral e subcoorte pós-angioplastia.</strong> O núcleo descritivo reúne 125.805 adultos com doença isquêmica do coração (CID-10 I20–I25) e 100.851 internações hospitalares (contadas por identificador distinto de internação). A subcoorte pós-angioplastia inclui 32.208 pacientes em sua primeira internação isquêmica com angioplastia coronariana e alta viva até 31/08/2025, com seguimento até 31/12/2025. Como o SIA registra apenas o mês de competência, os intervalos ambulatoriais são medidos em meses.</p>

<h2>3. Códigos de procedimentos e medicamentos (SIGTAP / APAC)</h2>
<table>
<thead><tr><th>Item</th><th>Códigos considerados</th><th>Observação</th></tr></thead>
<tbody>
<tr><td>Angioplastia coronariana (ICP)</td><td><code>0406030014</code>, <code>0406030022</code>, <code>0406030030</code>, <code>0406030049</code>, <code>0406030065</code>, <code>0406030073</code></td><td>Procedimento principal da AIH; <code>0406030049</code> identifica ICP primária</td></tr>
<tr><td>Clopidogrel 75 mg (CEAF)</td><td><code>0604330022</code></td><td>Registro de APAC no SIA/SUS após a alta</td></tr>
</tbody>
</table>

<h2>4. Análise estatística e sensibilidades</h2>
<ul>
<li><strong>Estimadores:</strong> proporções com intervalo de confiança de 95% (IC 95%) pelo método de Wilson; valores faturados e tempos de permanência por mediana e intervalo interquartil (P25–P75).</li>
<li><strong>Padronização:</strong> letalidade intra-hospitalar padronizada pelo método direto por faixa etária e sexo, usando a própria coorte como população padrão.</li>
<li><strong>Análises de sensibilidade:</strong> (1) restrição da alta até 31/05/2025 com seguimento até 30/09/2025 para mitigar incompletude dos últimos meses de 2025; (2) exclusão de usuários prevalentes com APAC de clopidogrel prévia à internação.</li>
<li><strong>Persistência e deslocamento:</strong> avaliação em marcos sucessivos (3, 6 e 12 meses) com denominadores aninhados por elegibilidade temporal, e estratificação por deslocamento intermunicipal na internação.</li>
</ul>

<h2>5. Proteção de dados e reprodutibilidade</h2>
<p>Toda célula com numerador, denominador ou complemento menor que 10 recebeu supressão primária. Quando apenas uma célula de um estrato era suprimida, aplicou-se supressão complementar à menor célula restante (como ocorreu entre Norte e Centro-Oeste na lacuna pós-ICP) para impedir reconstrução por subtração do total. Não houve tentativa de reidentificação. O relato segue as diretrizes RECORD e RECORD-PE (Benchimol et al., 2015; Langan et al., 2018).</p>

<h2>6. Limitações metodológicas</h2>
<ul>
<li><strong>Registro não é uso:</strong> a APAC mostra dispensação no CEAF, não adesão, e não captura Atenção Básica (CBAF), Farmácia Popular, farmácia hospitalar ou rede privada.</li>
<li><strong>Diferença regional pode refletir gestão estadual:</strong> o clopidogrel integra o Grupo 2 do CEAF (gestão estadual), com variação de elenco e fluxo entre unidades federativas.</li>
<li><strong>Coorte não populacional:</strong> o linkage concentra-se no Sudeste e na alta complexidade e exclui CEPs com mais de 2.500 pessoas; os resultados expressam volume e proporção na coorte, não incidência populacional.</li>
<li><strong>Seleção pelo critério de entrada:</strong> a exigência de dois registros do mesmo grupo com 3 meses ou mais de intervalo exclui quem morre no primeiro evento sem registro prévio, reduzindo a letalidade observada.</li>
<li><strong>Tempo e completude:</strong> os últimos meses de 2025 podem estar incompletos na origem e a granularidade mensal do SIA limita a precisão da janela de 3 meses.</li>
<li><strong>Desfechos e covariáveis ausentes:</strong> não há vinculação ao SIM (óbito exclusivamente intra-hospitalar), o valor faturado segue a tabela SUS (SIGTAP) e não o custo real, e faltam CNES, exames, tabagismo, escores de risco, genótipo e epigenética.</li>
</ul>

<h2>7. Referências</h2>
<ol>
<li>Oliveira GMM, Brant LCC, et al. Estatística Cardiovascular – Brasil 2023. <em>Arq Bras Cardiol</em>. 2024;121(2). doi:10.36660/abc.20240079</li>
<li>Grines CL, Bonow RO, Casey DE, et al. Prevention of premature discontinuation of dual antiplatelet therapy in patients with coronary artery stents. <em>J Am Dent Assoc</em>. 2007;138(5):652–655.</li>
<li>Redfors B, et al. Dual antiplatelet therapy discontinuation, platelet reactivity, and adverse outcomes after successful PCI. <em>JACC Cardiovasc Interv</em>. 2022.</li>
<li>Benchimol EI, Smeeth L, Guttmann A, et al. The RECORD Statement. <em>PLoS Med</em>. 2015;12(10):e1001885.</li>
<li>Langan SM, Schmidt SA, Wing K, et al. RECORD-PE. <em>BMJ</em>. 2018;363:k3532.</li>
<li>Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Nexus: a deterministic linkage framework for constructing longitudinal real-world data in Brazil's public health system. <em>Pharmacoepidemiol Drug Saf</em>. 2026;35:e70391.</li>
<li>Levine GN, Bates ER, Bittl JA, et al. 2016 ACC/AHA Guideline Focused Update on Duration of Dual Antiplatelet Therapy in Patients With Coronary Artery Disease. <em>J Am Coll Cardiol</em>. 2016;68(10):1082–1115.</li>
<li>Brasil. Ministério da Saúde. SECTICS / DAF. Relação Nacional de Medicamentos Essenciais (RENAME) e CEAF — Clopidogrel 75 mg.</li>
<li>Lee CR, Luzum JA, Sangkuhl K, et al. CPIC Guideline for CYP2C19 Genotype and Clopidogrel Therapy: 2022 Update. <em>Clin Pharmacol Ther</em>. 2022;112(5):959–967.</li>
</ol>"""


def montar(modo: str = "preliminar") -> Path:
    aviso = None  # faixa de "resultados preliminares" removida do topo (07/12/2026)
    noindex = modo == "preliminar"
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir(parents=True)
    construir(saida=SITE / "index.html", links=LINKS_HERO, aviso=aviso, noindex=noindex, links_rodape=LINKS_RODAPE)
    (SITE / "narrativa.html").write_text(_pagina("Narrativa", _narrativa(), aviso, noindex), encoding="utf-8")
    (SITE / "metodo.html").write_text(_pagina("Método", _metodo(), aviso, noindex), encoding="utf-8")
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


def publicar(site: Path, modo: str, repo: str = C.REPO_PAGES) -> str:
    """Envia outputs/site/ para a branch gh-pages de `repo` (histórico próprio, só arquivos do site).
    O padrão é o repositório público, o único com Pages (docs/VERSIONAMENTO_E_PUBLICACAO.md)."""
    remoto = f"https://github.com/{repo}.git"
    nome = _git("config", "user.name", cwd=C.RAIZ)
    email = _git("config", "user.email", cwd=C.RAIZ)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(site, tmp, dirs_exist_ok=True)
        _git("init", "-q", "-b", BRANCH, cwd=tmp)
        _git("-c", f"user.name={nome}", "-c", f"user.email={email}", "add", "-A", cwd=tmp)
        msg = f"Site CardioNexus v{C.VERSAO} ({modo}) — {datetime.now():%d/%m/%Y %H:%M}"
        _git("-c", f"user.name={nome}", "-c", f"user.email={email}", "commit", "-q", "-m", msg, cwd=tmp)
        subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                        "push", "-q", "--force", remoto, f"{BRANCH}:{BRANCH}"], cwd=tmp, check=True)
    return msg


def ativar_pages(repo: str = C.REPO_PAGES) -> str:
    r = subprocess.run(["gh", "api", f"repos/{repo}/pages"], capture_output=True, text=True)
    if r.returncode != 0:
        subprocess.run(["gh", "api", "-X", "POST", f"repos/{repo}/pages", "-f", f"source[branch]={BRANCH}",
                        "-f", "source[path]=/"], check=True, capture_output=True, text=True)
    url = subprocess.run(["gh", "api", f"repos/{repo}/pages", "--jq", ".html_url"], capture_output=True, text=True).stdout.strip()
    return url
