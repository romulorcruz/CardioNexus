# `src/cohort` — Montagem da Coorte

## Overview
Constrói as tabelas analíticas locais a partir dos arquivos Parquet brutos da base Nexus Cardiometabólico (`data/raw/`), aplicando os critérios de elegibilidade (`I20–I25`, `criterio_mesmo_grupo`, adultos ≥ 18 anos), deduplicação hospitalar e janelas pós-alta.

## Interface
- `[src/cohort/build.py:construir](con=None) -> dict`: executa a montagem via DuckDB e retorna um dicionário mapeando cada tabela ao seu `Path` de saída.
- `[src/cohort/build.py:_faixa_sql](col: str) -> str`: gera expressão SQL `CASE` para faixas etárias a partir de `config.FAIXAS`.
- `[src/cohort/build.py:_map_sql](col: str, mapa: dict) -> str`: gera expressão SQL `CASE` para mapeamento de strings.

## Invariants
- `[src/cohort/build.py:construir]` Universo `U` filtra `pacientes.parquet` para `teve_i20_i25 and criterio_mesmo_grupo and idade_indice >= 18`.
- `[src/cohort/build.py:construir]` Tabela de eventos `e` filtra `eventos_202*.parquet` para `base in ('sih_sp', 'sia_am')` nos pacientes de `U`.
- `[src/cohort/build.py:construir]` `aih0` deduplica o SIH (`base = 'sih_sp' and grupo_cardiometabolico = 'I20-I25'`) para 1 linha por `(patient_id, atendimento_id)`.
- `[src/cohort/build.py:construir]` `pos_alta_<cen>` seleciona a 1ª AIH aguda (`I20–I24`) com alta viva (`not obito`) e `alta <= alta_max`, calculando `pessoa_meses >= 0`.
- `[src/cohort/build.py:construir]` `pos_icp_<cen>` seleciona a 1ª AIH isquêmica com angioplastia (`angio`) com alta viva e `alta <= alta_max`, calculando `n_med_ceaf_pre` antes da internação-índice.

## Side Effects
- `[src/cohort/build.py:construir]` Cria `C.PROC` (`data/processed/`) e grava `paciente.parquet`, `aih.parquet`, `pos_alta_<cen>.parquet` e `pos_icp_<cen>.parquet` para cada cenário em `C.CENARIOS` (uso estritamente local, ignorado pelo Git).

## Verification
- Run: `uv run --with-requirements requirements.txt python -I -m src.cohort.build` (requer `data/raw/*.parquet` locais).
