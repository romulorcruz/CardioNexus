# `src/viz` — Estilo Visual e Tokens Matplotlib

## Overview
Aplica o Design System CardioNexus (`design/tokens.json` e `design/cardionexus.mplstyle`) sobre `SciencePlots` para figuras estáticas em Matplotlib, garantindo tipografia, formato pt-BR e rodapé padronizado.

## Interface
- `[src/viz/style.py:tokens]() -> dict`: lê e retorna `design/tokens.json`.
- `[src/viz/style.py:registrar_fontes]() -> list[str]`: registra as fontes `.ttf` de `design/fonts/` no `fontManager` do Matplotlib.
- `[src/viz/style.py:aplicar_estilo]() -> dict`: registra fontes, aplica `['science', 'no-latex', 'design/cardionexus.mplstyle']` e retorna `tokens()`.
- `[src/viz/style.py:formatador_br](casas=1) -> FuncFormatter`: formatador de ticks em pt-BR (vírgula decimal, ponto de milhar).
- `[src/viz/style.py:rodape](fig, T=None, y=-0.06) -> None`: adiciona o rodapé obrigatório do `tokens.json` na figura.

## Invariants
- `[src/viz/style.py:tokens]` Trata `design/tokens.json` como fonte única de verdade visual.
- `[src/viz/style.py:rodape]` Usa sempre `T['footer']` com `size_pt['note'] - 1` e cor `text.light.muted`.

## Side Effects
- `[src/viz/style.py:registrar_fontes]` Altera o `font_manager.fontManager` global do Matplotlib.
- `[src/viz/style.py:aplicar_estilo]` Altera `plt.rcParams` global via `plt.style.use`.

## Verification
- Run: `uv run --with matplotlib --with scienceplots python -I design/preview_sintetico.py . design/preview_sintetico.png` (roda sem `data/raw/`).
