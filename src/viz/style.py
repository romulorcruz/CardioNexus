"""Estilo CardioNexus para Matplotlib.

Uso:
    from src.viz.style import aplicar_estilo, tokens
    T = aplicar_estilo()            # registra fontes, aplica SciencePlots + estilo do projeto
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parents[2]
DESIGN = RAIZ / "design"


def tokens() -> dict:
    """Le design/tokens.json (fonte unica de verdade)."""
    return json.loads((DESIGN / "tokens.json").read_text(encoding="utf-8"))


def registrar_fontes() -> list[str]:
    """Registra todo TTF de design/fonts (Inter, Montserrat, IBM Plex Mono) sem instalar no sistema."""
    nomes = []
    for ttf in sorted((DESIGN / "fonts").rglob("*.ttf")):
        font_manager.fontManager.addfont(str(ttf))
        nomes.append(font_manager.FontProperties(fname=str(ttf)).get_name())
    return sorted(set(nomes))


def aplicar_estilo() -> dict:
    """Registra fontes e aplica ["science", "no-latex", cardionexus.mplstyle]."""
    import scienceplots  # noqa: F401  (registra os estilos 'science')

    registrar_fontes()
    plt.style.use(["science", "no-latex", str(DESIGN / "cardionexus.mplstyle")])
    return tokens()


def _br(valor: float, casas: int) -> str:
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatador_br(casas: int = 1) -> FuncFormatter:
    """Formatador de eixo pt-BR: virgula decimal, ponto de milhar."""
    return FuncFormatter(lambda v, _p: _br(v, casas))


def rodape(fig, T: dict | None = None, y: float = -0.06) -> None:
    """Rodape obrigatorio (fonte, natureza descritiva, supressao)."""
    T = T or tokens()
    fig.text(0, y, T["footer"], fontsize=T["typography"]["size_pt"]["note"] - 1,
             color=T["text"]["light"]["muted"], ha="left")
