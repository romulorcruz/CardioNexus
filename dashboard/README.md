# Dashboard CardioNexus — Planejamento Executivo e Arquitetura (Entrega B)

> Documento para **auditar, modificar e reescrever** o conteúdo dos painéis, **redimensionar** o layout e revisar a **engenharia** do dashboard. As regras analíticas estão em [`docs/METODO.md`](../docs/METODO.md); as visuais em [`design/README.md`](../design/README.md).

## 1. Requisitos (edital) → decisões
| Requisito do edital (itens 1.5, 5.1 e 6.1) | Decisão |
|---|---|
| "Dashboard ou retrato visual de uma afecção, com narrativa de uma página" | Dashboard + narrativa de 1 página (`outputs/entregas/B_retrato/documento_entrega_B.md`, local) |
| Principais achados; cenários; implicações para pacientes, serviços e SUS; insights | Cada painel = 1 achado em 1 frase; filtros como "cenários"; seção final de implicações |
| Critério: facilidade de uso, **interatividade**, experiência do usuário | Interatividade no navegador (filtros, dica por marca, alternância bruta × padronizada) |
| Envio em pasta de drive; formatos a divulgar | **Arquivo HTML único e autocontido** (abre offline, sem servidor, sem internet) + PDF de captura como reserva |
| Dados públicos, sem identificação | Dashboard lê apenas `outputs/agregados/` (pós-supressão `n < 10`) |

**Estático ou interativo?** O edital não exige dashboard estático; ele **pontua interatividade**. A solução é um **arquivo estático** (HTML único, sem servidor) com **interatividade embutida** (Plotly.js inline). Se a organização exigir imagem/PDF, exporta-se a captura do mesmo arquivo.

## 2. Arquitetura (fluxo unidirecional)
```
data/raw/*.parquet ──► [1] src/cohort/build.py ──► data/processed/*.parquet      (local, linha a linha, fora do Git)
                                     │
                                     ▼
                       [2] src/metrics/paineis.py ──► tabelas por métrica (memória)
                                     │
                                     ▼
                       [3] src/disclosure/supressao.py ──► outputs/agregados/*.csv   (pós-supressão)
                                     │
                     ┌───────────────┴────────────────┐
                     ▼                                ▼
     [4a] src/dashboard/build.py              [4b] src/viz/ (figuras do resumo)
      + dashboard/paineis.yaml                       + design/tokens.json
      + design/tokens.json
                     ▼
     outputs/dashboard/cardionexus_dashboard.html  (arquivo único)
```
Execução completa: `python -I run_pipeline.py` (ver §8). Cada camada só lê a anterior; o dashboard **nunca** lê `data/`.

## 3. Princípio de edição: conteúdo em configuração, não em código
Todo o conteúdo editável de cada painel vive em [`paineis.yaml`](paineis.yaml). Para reescrever um título, trocar um gráfico, mudar largura ou filtros, **edita-se só o YAML** e roda-se `python -I -m src.dashboard.build`. O código (`src/dashboard/`) só sabe desenhar **tipos** de gráfico.

| Campo do painel | Função | Exemplo |
|---|---|---|
| `id` | identificador estável (usado na narrativa e no resumo) | `P4` |
| `secao` | agrupamento visual na página | `Desfecho` |
| `titulo` | **achado em uma frase** (escrito pela equipe após validar os números) | — |
| `pergunta` | pergunta que o painel responde (subtítulo) | "Há diferença regional após padronizar?" |
| `tabela` | arquivo de `outputs/agregados/` | `D2_letalidade_regiao.csv` |
| `grafico` | tipo registrado no código (§4) | `pontos_ic` |
| `x`, `y`, `cor_por`, `ordem` | mapeamento visual | `cor_por: regiao` |
| `filtros` | dimensões oferecidas como cenário (máx. 1 por painel) | `[sexo]` |
| `largura` | colunas na grade de 12 | `6` |
| `altura` | altura em px | `360` |
| `eixo` | título do eixo de valor (unidade explícita) | `"% das internações"` |
| `escala` | `log` quando os valores do painel variam mais de 10x | `log` |
| `nota` | quem está incluído e como ler a marca, em linguagem simples (gaveta "Como ler este gráfico") | — |
| `limitacao` | a ressalva que muda a leitura, em uma linha (rodapé do cartão, com ◇) | — |
| `legenda_texto` | item extra da chave de leitura sob o gráfico (ex.: significado dos códigos CID). As demais marcas (traço de incerteza, hachura `n<10`, "Sem informação", linha do total, tracejado de 2025, cores do funil) entram sozinhas, a partir dos dados | `"I20–I24: angina e infarto · I25: doença isquêmica crônica"` |

`paineis.yaml` guarda títulos sem números. As frases-achado com números ainda não validadas ficam em `outputs/achados.yaml` (local, fora do Git) e substituem os títulos na geração; depois de validadas, passam para `paineis.yaml`. Cada geração roda `src/dashboard/validar.py`, que confere todo gráfico contra o CSV de origem (estimativas, células suprimidas, formato do eixo em cada estado do menu, títulos de eixo e legendas).

## 4. Tipos de gráfico disponíveis (`src/dashboard/graficos.py`)
| Tipo | Uso | Regras do design system aplicadas |
|---|---|---|
| `kpi` | números-herói do cabeçalho | sem gráfico; rótulo + unidade + período |
| `linha_ano` | série 2022–2025 | 2025 tracejado e marcado "(parcial)" no eixo |
| `mapa_uf` | indicadores por UF (P3) | malha IBGE em `design/geo/br_uf.json`, sem mapa-base externo; UF suprimida em cinza com "n<10" |
| `barras_h` | proporções por categoria, com IC | ordenadas por valor; "Sem informação" no fim, em cinza |
| `barras_agrupadas` | duas séries por categoria | legenda + rótulo direto; cor por entidade |
| `pontos_ic` | estimativas com IC (bruta × padronizada) | bruta vazada cinza; padronizada cheia |
| `funil_jornada` | funil da jornada assistencial (`P0`) | conecta `K_kpis.csv` e `H8_persistencia.csv` |
| `texto` | implicações, limitações, hipótese | sem gráfico |

Novo tipo = nova função em `graficos.py` registrada no dicionário `TIPOS`; nenhum outro arquivo muda.

## 5. Layout (Jornada Única em 4 Atos, grade de 12 colunas, largura máx. 1280 px)
| Ordem | Ato | Painéis | Largura |
|---|---|---|---|
| 0 | Cabeçalho | título oficial, 5 KPIs (`K1`–`K5`, incluindo ponte ICP) | 12 |
| 1 | Ato 1 · Funil da Jornada | `P0` funil 125.805 → 100.851 → 45.727 → 32.208 → 22,0% → 16,4% | 12 |
| 2 | Ato 2 · Hospital e Território | `P1` · `P1b` (7·5), `P2` · `P2b` (6·6), `P3` · `P3b` (7·5), `P4` · `P4b` (7·5) | 12 |
| 3 | Ato 3 · Paradoxo Pós-Alta | `P5` (12), `P6` (12), `P6b` cascata 3/6/12m · `P6c` deslocamento × lacuna (6·6) | 12 |
| 4 | Ato 4 · Impacto SUS e Limitações | `Q1` implicações · `Q2` 6 limitações (METODO §9) · `Q3` próximos passos | 4 · 4 · 4 |
| 5 | Rodapé | PICOT (sem clopidogrel × atorvastatina), método, fontes, reprodutibilidade | 12 |

**Redimensionar:** mudar `largura`/`altura` no YAML; abaixo de 900 px a grade colapsa para 1 coluna (CSS). Tipografia do dashboard = tokens × `dashboard_scale` (1,6).

## 6. Interatividade e proteção de divulgação
- Filtros implementados como **menus no próprio gráfico** (Plotly `updatemenus`): cada opção já é uma série pré-calculada e suprimida; nada é recalculado no navegador.
- **Máximo de dois estratos simultâneos** por série (região × um filtro), conforme METODO §6, para impedir recuperar células suprimidas por subtração.
- Dica por marca: estimativa, IC 95%, numerador/denominador (apenas se ≥ 10) e aviso "suprimido (n<10)".
- Sem dados individuais, sem chamadas de rede, sem cookies.

## 7. Narrativa de uma página (Entrega B)
Texto final em `outputs/entregas/B_retrato/documento_entrega_B.md` (local; o modelo inicial foi arquivado fora do repositório). Estrutura seguida (≈ 450 palavras): contexto → o que foi feito → 3–4 achados (cada um referenciando um `id` de painel) → implicações para pacientes, serviços e SUS → limitações → próximos passos. A versão preenchida com números fica em `outputs/` até validação.

## 8. Engenharia
| Item | Decisão |
|---|---|
| Linguagem | Python 3.11+, DuckDB (coorte), pandas (métricas), Plotly (dashboard), Matplotlib + SciencePlots (figuras do resumo) |
| Dependências | `requirements.txt`; execução com `uv run --with-requirements requirements.txt python -I run_pipeline.py` |
| Reprodutibilidade | um comando regenera tudo; parâmetros (datas de corte, sensibilidade) em `src/config.py` |
| Tamanho do HTML | Plotly.js embutido uma única vez (~4 MB); figuras compartilham a biblioteca |
| Privacidade | `data/` e `outputs/` fora do Git; `outputs/agregados/` só vira versionável após validação da equipe |
| Testes | `src/qa.py`: deduplicação de AIH, reconciliação de totais, varredura de supressão em todas as saídas |
| Acessibilidade | contraste dos tokens; tabela de dados acessível por painel (botão "ver dados"); texto alternativo |

## 9. Fluxo de auditoria e revisão
1. Rodar `run_pipeline.py` → conferir `outputs/qa_relatorio.md` (todas as verificações `OK`).
2. Revisar `outputs/agregados/` (números) contra o funil de seleção (notas locais, fora do Git).
3. Escrever `titulo` (achado) de cada painel no YAML; regenerar.
4. Abrir o HTML, conferir cada painel com o checklist do design system (§5 do `design/README.md`).
5. Exportar PDF de captura (Imprimir → Salvar como PDF) como reserva.

## 10. Backlog (não bloqueia a entrega)
Modo escuro com alternância; exportação PNG por painel; filtro por UF no mosaico; tradução EN.

## Publicação (GitHub Pages)

O site público tem três páginas: dashboard (`index.html`), narrativa e método (METODO renderizado), além do pôster. A narrativa e o método aparecem no fim do dashboard, em "Informações complementares". As tabelas agregadas não são oferecidas para download. Ele é montado em `outputs/site/` e enviado para a branch `gh-pages`, que guarda só esses arquivos e tem histórico próprio. O repositório (código, wiki, PDFs, dados) continua privado; apenas o conteúdo da `gh-pages` é servido.

```
uv run --with-requirements requirements.txt python -I run_pipeline.py
uv run --with-requirements requirements.txt python -I publicar_site.py              # monta e confere
uv run --with-requirements requirements.txt python -I publicar_site.py --publicar   # envia (modo preliminar)
uv run --with-requirements requirements.txt python -I publicar_site.py --final --publicar
```

Travas (`src/publicacao.py`), qualquer falha bloqueia a publicação:
- `verificar()` da supressão em todos os CSVs de `outputs/agregados/`;
- validação do dashboard contra os agregados (`src/dashboard/validar.py`);
- varredura do site por caminhos locais e e-mails;
- modo `final` exige que `outputs/achados.yaml` não exista (frases já validadas em `paineis.yaml`).

O modo preliminar (padrão) mostra uma faixa de aviso no topo e pede aos buscadores que não indexem o site. Para conferir antes de publicar, sirva `outputs/site/` (configuração `site` em `.claude/launch.json`, porta 8766).
