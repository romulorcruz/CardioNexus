# Pôster A0 CardioNexus

Pôster científico no template oficial do Study-a-thon 2026 (A0 retrato, 84,1 × 118,9 cm). Segue o projeto como o `METODO` v1.2 o define: o título oficial (com o subtítulo da Entrega A), a pergunta e a jornada em 4 atos do dashboard (`dashboard/paineis.yaml`). O foco é o achado pós-ICP da Entrega A (H8), com carga hospitalar, letalidade e território como contexto. O código fica em [`src/poster/`](../src/poster/README.md). Esta pasta guarda só o que se edita à mão, sem nenhum número.

## O que fica aqui

| Arquivo | Papel | Edite quando |
|---|---|---|
| `Study-a-thon 2026 - Template de poster.pptx` | Template do evento (cores, cartões, logos). Só local: fica fora do Git (`.gitignore`) por trazer logos de parceiros. Nunca é alterado: o build copia e preenche | Nunca |
| `conteudo.json` | Todos os textos do pôster, por seção, com `{fato}` no lugar de números, `[@chave]` para citar e `**negrito**`. Os Resultados são uma lista ordenada de elementos (subtítulo, destaque, gráfico, texto, nota); o Retrato tem KPIs, o bloco de valor faturado da AIH, o gráfico de volume e texto | Mudar redação ou a ordem dos Resultados |
| `fatos.json` | Cada número citado no texto: tabela de `outputs/agregados`, filtro da linha e formato | Citar um número novo |
| `figuras.json` | Os 5 gráficos nativos (letalidade padronizada por região, lacuna por região, por perfil, persistência e volume anual): tabela, categorias, cores e escala | Mudar um gráfico |
| `referencias.bib` | BibTeX das referências da Entrega A (DOIs conferidos em `wiki/sources/`) | Acrescentar referência |

Geometria (posição de cada elemento, pelo `id` usado em `conteudo.json`) e tamanhos de fonte ficam em [`src/poster/layout.py`](../src/poster/layout.py).

## Gerar e validar

```powershell
uv run --with-requirements requirements.txt python -I src/poster/build.py
```

```powershell
uv run --with-requirements requirements.txt python -I src/poster/validar.py
```

O `run_pipeline.py` faz os dois passos no fim (etapa 6/6). O build lê só `outputs/agregados/*.csv`, nunca `data/`.

Saídas em `outputs/poster/` (fora do Git, como todo `outputs/`):

- `CardioNexus_poster_A0.pptx`: editável. Os gráficos são nativos do PowerPoint.
- `CardioNexus_poster_A0.pdf`: gerado pelo LibreOffice, se estiver instalado.
- `poster_texto.md`: o texto final com números e referências já resolvidos, para revisar sem abrir o PowerPoint.
- `poster_fatos.json`: os números usados, as referências citadas e o que ficou sem uso.

## Regras

- **Nenhum número digitado.** Todo número do texto vem de `fatos.json`, e o validador falha se achar no pôster um percentual ou número com milhar sem origem.
- **Supressão.** Um fato ou categoria de gráfico que caia em célula suprimida (`n < 10`) interrompe o build.
- **Citações.** Numeradas pela ordem da primeira citação. Só as citadas entram em Referências; as demais entradas do `.bib` aparecem como aviso no build.
- **Terminologia** do `AGENTS.md` §5 ("proporção na coorte", "valor faturado da AIH (tabela SUS; mediana e IQR)").
- **Edição manual no PowerPoint** se perde no próximo build. Para ajuste fino de última hora, edite o `.pptx` gerado e não rode o build de novo, ou leve a mudança para `conteudo.json` / `layout.py`.
