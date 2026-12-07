# `src/poster` — Pôster A0 sobre o template do evento

## Overview
Preenche o template `.pptx` do Study-a-thon 2026 com os textos de `poster/conteudo.json`, os números de `outputs/agregados/*.csv` (via `poster/fatos.json`), gráficos nativos (`poster/figuras.json`) e as referências de `poster/referencias.bib`. Não recria nada do template: troca o texto das caixas existentes e acrescenta caixas copiadas de uma caixa do próprio template.

## Interface
- `[src/poster/dados.py:fatos]() -> dict[str, str]`: resolve `poster/fatos.json` em textos formatados pt-BR (`pct1`, `pct2`, `milhar`, `brl`, `ic_pct1`, `iqr_brl`, `max_dif_pp`).
- `[src/poster/dados.py:series](fig) -> list[dict]`: valores, rótulos e cores de uma figura de `poster/figuras.json`.
- `[src/poster/bib.py:ler](caminho) -> dict` e `vancouver_curta(entrada) -> str`: leitor BibTeX mínimo (sem dependência) e formato curto do pôster.
- `[src/poster/texto.py:Redator]`: preenche `{fato}`, numera `[@chave]` pela ordem de leitura e lista as referências citadas; `trechos(s)` separa `**negrito**`.
- `[src/poster/ooxml.py:escrever / nova_caixa / posicionar / remover]`: edição do XML do slide preservando `rPr`/`pPr` do template.
- `[src/poster/graficos.py:desenhar](slide, nome, fig, series, geo, gap)`: barras, colunas e colunas empilhadas nativas, com rótulo por ponto.
- `[src/poster/layout.py]`: cores do tema, tamanhos (pt), nomes das caixas do template e geometria das caixas novas (`RESULTADOS` indexado pelo `id` de cada elemento de `conteudo.json`).
- `[src/poster/build.py:construir](saida_dir=None, gerar_pdf=True) -> dict`: grava `.pptx`, `.pdf` (LibreOffice), `poster_texto.md` e `poster_fatos.json` em `outputs/poster/`.
- `[src/poster/validar.py:main]() -> int`: número de falhas.

## Invariants
- `[src/poster/dados.py:linha]` Exige exatamente uma linha por filtro e recusa célula suprimida.
- `[src/poster/build.py:montar]` Pede os textos na ordem de leitura do pôster, para que a numeração das citações siga a leitura. Os Resultados são desenhados na ordem de `conteudo.json["resultados"]["elementos"]`; um elemento sem geometria em `layout.RESULTADOS` interrompe o build.
- `[src/poster/validar.py:main]` Falha se um gráfico diferir do CSV, se houver percentual ou número com milhar sem fato de origem, se sobrar marcação (`{…}`, `[@`, `**`) ou texto de exemplo do template (`XX`), ou se o número de referências listadas diferir do de citadas.
- Lê apenas `outputs/agregados/`, nunca `data/`.

## Side Effects
- `[src/poster/build.py:construir]` Cria `outputs/poster/` e chama o LibreOffice (`soffice --headless --convert-to pdf`) quando disponível. Sem o template em `poster/`, avisa e não gera nada.

## Verification
- Run: `uv run --with-requirements requirements.txt python -I src/poster/build.py`
- Run: `uv run --with-requirements requirements.txt python -I src/poster/validar.py`
