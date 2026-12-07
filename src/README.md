# `src` Blueprint — Pipeline Analítico, Dashboard e Publicação

## System Overview
Pacote Python que implementa o fluxo unidirecional do CardioNexus: montagem da coorte (`cohort`) → cálculo de métricas (`metrics`) → supressão estatística (`disclosure`) → geração/validação do dashboard (`dashboard` e `viz`) e do pôster A0 (`poster`) → auditoria de QA (`qa.py`) e publicação estática (`publicacao.py`).

## Local Interface & Invariants
- `[src/config.py]`: define constantes de caminho (`RAIZ`, `RAW`, `PROC`, `OUT`, `AGREG`, `DASH_OUT`, `DASH_CFG`, `TOKENS`), limiar `N_MIN = 10`, cenários (`principal`, `sens`), códigos SIGTAP/CEAF (`CLOPIDOGREL`, `ATORVA`, `ANGIO`), faixas etárias e mapeamentos geográficos (`UF_REGIAO`, `ESTADO_SIGLA`).
- `[src/qa.py:relatorio](resultado: dict) -> bool`: verifica `0` duplicatas de `atendimento_id` em `aih.parquet`, `0` linhas com `idade_aih < 18`, reconciliação `D1_volume_ano` × `K_kpis`, ausência de células `< N_MIN` não suprimidas, e grava `outputs/qa_relatorio.md`.
- `[src/publicacao.py:checar / montar / varrer / publicar / ativar_pages]`: valida todas as tabelas e o dashboard, gera `outputs/site/` (`index.html`, `narrativa.html`, `metodo.html`, `dados.html`, `.nojekyll`, `robots.txt`), varre contra vazamentos de caminhos locais/e-mails e publica em `gh-pages` quando solicitado.

## Subdirectories & System Boundaries
- **cohort**: [./cohort/README.md](./cohort/README.md) — Leitura dos Parquets brutos em `data/raw/`, elegibilidade `I20–I25`, deduplicação SIH e janelas pós-alta/pós-ICP.
- **metrics**: [./metrics/README.md](./metrics/README.md) — Proporções (Wilson), taxas (Poisson), medianas/IQR e padronização direta por idade e sexo.
- **disclosure**: [./disclosure/README.md](./disclosure/README.md) — Supressão primária (`n < 10`) e supressão complementar iterativa.
- **dashboard**: [./dashboard/README.md](./dashboard/README.md) — Geração do HTML autocontido e validação contra os CSVs de origem.
- **poster**: [./poster/README.md](./poster/README.md) — Pôster A0 sobre o template do evento: textos em `poster/conteudo.json`, números via `poster/fatos.json`, gráficos nativos e BibTeX.
- **viz**: [./viz/README.md](./viz/README.md) — Registro de fontes, tokens visuais (`design/tokens.json`) e estilo Matplotlib.

## Global Invariants
- Nenhuma camada de visualização (`dashboard`, `poster`, `viz`, `publicacao`) lê `data/raw/` ou `data/processed/`; apenas `outputs/agregados/*.csv` pós-supressão.
- `src/publicacao.py:checar('final')` bloqueia publicação se `outputs/achados.yaml` (rascunho local de frases-achado) ainda existir, garantindo que apenas títulos validados em `dashboard/paineis.yaml` sejam publicados.

## System Verification
- Run: `uv run --with-requirements requirements.txt python -I run_pipeline.py`
