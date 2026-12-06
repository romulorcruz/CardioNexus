# `src/dashboard` — Geração e Validação do Dashboard HTML

## Overview
Gera o dashboard interativo como arquivo HTML único autocontido (`cardionexus_dashboard.html`) a partir de `dashboard/paineis.yaml`, `design/tokens.json` e `outputs/agregados/*.csv`, validando cada gráfico contra os CSVs de origem.

## Interface
- `[src/dashboard/build.py:construir](saida=None, links=None, aviso=None, noindex=False) -> str`: constrói o HTML autocontido com KPIs, faixa de `Principais insights`, menus interativos e tabelas expansíveis.
- `[src/dashboard/graficos.py:TIPOS]`: dicionário mapeando `linha_ano`, `pontos_ic`, `barras_h`, `barras_agrupadas` e `mapa_uf` para suas funções construtoras `go.Figure`.
- `[src/dashboard/validar.py:validar_painel](p, T) -> list[str]` e `validar_kpis(cfg) -> list[str]`: conferem fidelidade numérica, supressão e eixos.
- `[src/dashboard/validar.py:main]() -> int`: entrypoint CLI que valida KPIs, painéis e o HTML gerado.

## Invariants
- `[src/dashboard/build.py:_titulo]` Remove marcadores `[ACHADO A VALIDAR]` / `[A VALIDAR]` e aplica escape HTML.
- `[src/dashboard/build.py:_tabela]` Células suprimidas são exibidas como `n<10`; tabelas exibem até 60 linhas.
- `[src/dashboard/graficos.py:_eixo_valor]` Redefine todos os atributos do eixo em cada estado de menu para não herdar formatação da métrica anterior.
- `[src/dashboard/validar.py:main]` Falha (retorno ≠ 0) se houver estimativa fora do gráfico, valor inventado, célula suprimida sem rótulo `n<10`, ou marcador `[a validar]` no HTML.

## Side Effects
- `[src/dashboard/build.py:construir]` Cria `C.DASH_OUT` e grava `outputs/dashboard/cardionexus_dashboard.html`.
- `[src/dashboard/graficos.py:_geo]` Lê `design/geo/br_uf.json` e armazena em cache global `_GEO`.

## Verification
- Run: `uv run --with-requirements requirements.txt python -I -m src.dashboard.validar`
