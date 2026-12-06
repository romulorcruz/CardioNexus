# `src/disclosure` — Proteção de Divulgação e Supressão (`n < 10`)

## Overview
Implementa e audita a regra de supressão primária (`n < 10`) e supressão complementar iterativa em todas as tabelas agregadas antes de qualquer exportação para o dashboard ou site.

## Interface
- `[src/disclosure/supressao.py:aplicar](df: pd.DataFrame) -> pd.DataFrame`: retorna cópia de `df` com supressão primária e complementar aplicadas.
- `[src/disclosure/supressao.py:verificar](df: pd.DataFrame) -> list[str]`: audita `df` contra violações de privacidade e retorna lista de erros.
- `[src/disclosure/supressao.py:_primaria](r: pd.Series) -> bool`: avalia o limiar `N_MIN` conforme o `tipo` da linha.
- `[src/disclosure/supressao.py:_complementar](df: pd.DataFrame) -> None`: aplica supressão complementar iterativa *in-place*.

## Invariants
- `[src/disclosure/supressao.py:_primaria]` Dispara supressão primária quando: `proporcao` tem `den < N_MIN`, `num < N_MIN` ou `(den - num) < N_MIN`; `taxa` tem `num < N_MIN` ou `n_pacientes < N_MIN`; `mediana` tem `den < N_MIN`; `contagem` tem `num < N_MIN`.
- `[src/disclosure/supressao.py:_complementar]` Para tipos aditivos (`contagem`, `proporcao`, `taxa`, exceto `estrato_1 == 'Total'`), se uma partição tem `len(g) > 1` e `suprimido.sum() == 1`, a menor célula restante também é suprimida até convergência.
- `[src/disclosure/supressao.py:aplicar]` Linhas suprimidas recebem `np.nan` em `estimativa`, `ic_inf`, `ic_sup`, e qualquer contador `< N_MIN` é zerado para `np.nan`.

## Side Effects
- None.

## Verification
- Run: `uv run --with-requirements requirements.txt python -I run_pipeline.py` (executa `supressao.verificar` em todas as tabelas).
