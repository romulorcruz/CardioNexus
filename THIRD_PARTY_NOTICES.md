# Componentes de terceiros e créditos

## Dados

- **Nexus Cardiometabólico** (Precision Data, a partir de dados públicos do DATASUS). Não redistribuída; uso conforme os Termos de Uso de Dados do Study-a-thon RWE Brasil 2026. Metodologia: Oliveira JCB et al. *Pharmacoepidemiol Drug Saf*. 2026;35(6):e70391. doi:10.1002/pds.70391
- **Malha das Unidades da Federação** (`design/geo/br_uf.json`): Instituto Brasileiro de Geografia e Estatística (IBGE), API de malhas geográficas v3.

## Pôster

- O pôster (`poster/`, PDF publicado no site) foi gerado sobre o template oficial do Study-a-thon RWE Brasil 2026. O template e os logos pertencem à organização (Dasa) e aos apoiadores (ABSS, Precision Data e Myralis). Aparecem apenas no PDF da entrega, não estão incluídos neste repositório e não são cobertos pelas licenças MIT ou CC BY 4.0.

## Fontes tipográficas (SIL Open Font License 1.1)

Distribuídas com as respectivas licenças, sem alteração.

| Fonte | Pasta | Copyright |
|---|---|---|
| Inter | `design/fonts/inter/` (licença em `OFL.txt`) | The Inter Project Authors |
| Montserrat | `design/fonts/montserrat/` (licença em `OFL.txt`) | The Montserrat.Git Project Authors |
| IBM Plex Mono | `design/fonts/ibm-plex-mono/` (licença em `OFL.txt`) | IBM Corp., Reserved Font Name "Plex" |

Os arquivos TTF da IBM Plex Mono foram convertidos dos WOFF2 oficiais (pacote `@ibm/plex-mono` 2.5.0), sem alteração dos glifos.

## Bibliotecas

Instaladas por `requirements.txt`, não incluídas no repositório: DuckDB, pandas, PyArrow, Plotly, PyYAML, Matplotlib, SciencePlots, SciPy e Python-Markdown, cada uma sob a própria licença.

## Ferramentas e assistência por IA

- O código, a documentação e o design system foram desenvolvidos com assistência do **Claude Code** (Anthropic). Todas as decisões analíticas, a revisão dos resultados e a autoria são da equipe de autores listada no [`README.md`](README.md#autores).
- Durante o planejamento foram usadas *agent skills* de [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) (licença MIT), entre elas `scientific-critical-thinking` e `scientific-brainstorming`. Elas não estão incluídas neste repositório.
- A paleta categórica foi conferida com o validador de daltonismo da skill `dataviz` do Claude Code.
