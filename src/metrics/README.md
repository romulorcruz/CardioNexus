# `src/metrics` — Cálculo de Métricas e Tabelas Agregadas

## Overview
Calcula proporções, taxas por pessoas-mês, medianas/IQR e letalidade padronizada por idade e sexo para todos os painéis do estudo, aplicando supressão estatística antes de gravar os CSVs agregados.

## Interface
- `[src/metrics/estat.py:wilson](k, n) -> tuple[float, float, float]`: proporção e IC 95% de Wilson.
- `[src/metrics/estat.py:poisson_taxa](eventos, pessoa_tempo, por=100.0) -> tuple[float, float, float]`: taxa e IC 95% exato de Poisson.
- `[src/metrics/estat.py:proporcoes](df, flag, painel, metrica, unidade, e1=None, e2=None, nota='') -> list[dict]`: proporções estratificadas com IC de Wilson.
- `[src/metrics/estat.py:medianas](df, col, painel, metrica, unidade, e1=None, nota='') -> list[dict]`: medianas e intervalo interquartil (P25–P75).
- `[src/metrics/estat.py:padronizada](df, flag, grupo, estratos) -> pd.DataFrame`: padronização direta por faixa etária e sexo usando a distribuição total de `df`.
- `[src/metrics/paineis.py:gerar]() -> dict`: gera todas as tabelas do núcleo descritivo (`kpis`, `d1_*`, `d2_*`, `h3_*`, `h8_icp`, `h8_persistencia`, `h8_deslocamento`, `h9_*`), aplica supressão e retorna `{'tabelas': ..., 'erros': ...}`.

## Invariants
- `[src/metrics/estat.py:wilson]` Retorna `(np.nan, np.nan, np.nan)` se `n <= 0` e limita os limites do IC em `[0.0, 1.0]`.
- `[src/metrics/estat.py:poisson_taxa]` Retorna `(np.nan, np.nan, np.nan)` se `pessoa_tempo <= 0`.
- `[src/metrics/estat.py:padronizada]` Marca `estimavel=False` com `NaN` se algum estrato tiver `count == 0` ou estiver ausente no grupo.
- `[src/metrics/paineis.py:gerar]` Toda tabela passa por `supressao.aplicar(df)` e `supressao.verificar(df)` antes de ser gravada.

## Side Effects
- `[src/metrics/paineis.py:gerar]` Cria `C.AGREG` (`outputs/agregados/`) e grava os arquivos CSV UTF-8 do núcleo descritivo (`K_kpis.csv`, `D1_*`, `D2_*`, `H3_*`, `H8_*`, `H9_*`).

## Verification
- Run: `uv run --with-requirements requirements.txt python -I -c "import sys; sys.path.insert(0,'.'); from src.metrics.paineis import gerar; print(gerar()['erros'])"`
