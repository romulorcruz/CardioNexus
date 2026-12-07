"""Parâmetros do pipeline (METODO). Alterar aqui, nunca no meio do código."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
PROC = RAIZ / "data" / "processed"
OUT = RAIZ / "outputs"
AGREG = OUT / "agregados"
DASH_OUT = OUT / "dashboard"
DASH_CFG = RAIZ / "dashboard" / "paineis.yaml"
TOKENS = RAIZ / "design" / "tokens.json"
LOGO = RAIZ / "design" / "logo" / "cardionexus_logo.png"
SIMBOLO = RAIZ / "design" / "logo" / "cardionexus_simbolo.png"
POSTER_CFG = RAIZ / "poster"  # conteudo.json, fatos.json, figuras.json, referencias.bib, template
POSTER_TEMPLATE = POSTER_CFG / "Study-a-thon 2026 - Template de poster.pptx"

# Versão do produto (SemVer). Aparece no rodapé do dashboard e do site; a tag de mesmo nome marca o repositório público.
VERSAO = (RAIZ / "VERSION").read_text(encoding="utf-8").strip() if (RAIZ / "VERSION").exists() else "dev"
# Único repositório que publica o GitHub Pages (é o link citado nas Entregas A e B).
REPO_PAGES = "romulorcruz/CardioNexus"
POSTER_OUT = OUT / "poster"

N_MIN = 10  # supressão: células com n < 10

# Cenários de datas (METODO §3): alta máxima e fim do seguimento
CENARIOS = {
    "principal": {"alta_max": "2025-08-31", "fim_seg": "2025-12-31"},
    "sens": {"alta_max": "2025-05-31", "fim_seg": "2025-09-30"},
}
JANELA_MESES = 3

CLOPIDOGREL = "0604330022"
ATORVA = {"0604360010": 10, "0604360029": 20, "0604360037": 40, "0604360045": 80}
ANGIO = ["0406030014", "0406030022", "0406030030", "0406030049", "0406030065", "0406030073"]
ICP_PRIMARIA = "0406030049"

FAIXAS = [(18, 49, "18–49"), (50, 59, "50–59"), (60, 69, "60–69"), (70, 79, "70–79"), (80, 200, "80+")]
ORDEM_FAIXA = [f[2] for f in FAIXAS]
ORDEM_REGIAO = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
ORDEM_RACA = ["Branca", "Parda", "Preta", "Amarela", "Indígena", "Sem informação"]

UF_REGIAO = {
    "AC": "Norte", "AP": "Norte", "AM": "Norte", "PA": "Norte", "RO": "Norte", "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste", "PB": "Nordeste",
    "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}
# nome do estado (sem acento, minúsculo) -> sigla
ESTADO_SIGLA = {
    "acre": "AC", "amapa": "AP", "amazonas": "AM", "para": "PA", "rondonia": "RO", "roraima": "RR",
    "tocantins": "TO", "alagoas": "AL", "bahia": "BA", "ceara": "CE", "maranhao": "MA", "paraiba": "PB",
    "pernambuco": "PE", "piaui": "PI", "rio grande do norte": "RN", "sergipe": "SE",
    "distrito federal": "DF", "goias": "GO", "mato grosso": "MT", "mato grosso do sul": "MS",
    "espirito santo": "ES", "minas gerais": "MG", "rio de janeiro": "RJ", "sao paulo": "SP",
    "parana": "PR", "rio grande do sul": "RS", "santa catarina": "SC",
}
