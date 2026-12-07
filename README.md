<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="design/logo/cardionexus_logo_escuro.png"><img src="design/logo/cardionexus_logo.png" alt="CardioNexus" width="260"></picture></p>

<p align="center"><strong>Doença Isquêmica do Coração no SUS: Carga Hospitalar e Desigualdades Assistenciais (2022–2025)</strong></p>

<p align="center">
  <a href="https://romulorcruz.github.io/CardioNexus/"><img src="design/btn_abrir_dashboard.svg" alt="Abrir Dashboard Interativo →" height="56"></a>
</p>

<p align="center">
  <a href="https://romulorcruz.github.io/CardioNexus/narrativa.html"><img src="https://img.shields.io/badge/narrativa-1_p%C3%A1gina-0C2D52?style=for-the-badge" alt="Narrativa"></a>
  <a href="https://romulorcruz.github.io/CardioNexus/metodo.html"><img src="https://img.shields.io/badge/sobre_os_dados-m%C3%A9todo-00959F?style=for-the-badge" alt="Sobre os dados"></a>
  <a href="https://romulorcruz.github.io/CardioNexus/poster/CardioNexus_poster_A0.pdf"><img src="https://img.shields.io/badge/p%C3%B4ster-PDF_A0-4F6275?style=for-the-badge" alt="Pôster"></a>
</p>

<p align="center"><sub>Uma página só, no navegador ou no celular, sem instalar nada. Veja <a href="#como-usar-o-dashboard">como usar o dashboard</a>.</sub></p>

<p align="center"><img src="design/divisor_ecg.svg" alt="" width="100%"></p>

Projeto apresentado na 1ª edição do Study-a-thon RWE Brasil (2026, tema saúde cardiovascular). Este repositório contém o pipeline reprodutível, o dashboard e o design system. **Não contém dados**: a base Nexus Cardiometabólico é de acesso restrito aos inscritos no evento.

- **Plano analítico:** [`docs/METODO.md`](docs/METODO.md)
- **Versões:** o que mudou em cada versão está no [`CHANGELOG.md`](CHANGELOG.md); cada versão tem uma tag (`v0.9.0`, `v1.0.0-rc.1`, …). O rodapé do dashboard mostra a versão que está no ar.

---

## Como usar o dashboard

O [dashboard](https://romulorcruz.github.io/CardioNexus/) se lê de cima para baixo, como uma jornada em quatro atos: da internação ao registro de clopidogrel 12 meses depois da alta.

| Onde | O que tem | Como usar |
|---|---|---|
| **Topo** | Título, pergunta do estudo e a linha de internações por ano | O trecho tracejado de 2025 marca meses ainda incompletos |
| **Faixa azul de números** | Pessoas na coorte, internações, letalidade no hospital, valor faturado da AIH e % com angioplastia | Passe o mouse (ou toque) em cada número para ver a definição e o IC 95% |
| **Quatro sinais da jornada** | Os quatro achados principais, na ordem da jornada | "Ver no painel" leva ao gráfico que sustenta cada achado |
| **Barra dos atos** (fica fixa ao rolar) | Ato 1 · Funil da jornada · Ato 2 · Hospital e território · Ato 3 · Paradoxo pós-alta · Ato 4 · Impacto para o SUS e limitações | Clique para pular direto para um ato |
| **Cartões de gráfico** (P0 a P6b) | O título é o achado em uma frase; logo abaixo vem a pergunta que o gráfico responde | Passe o mouse sobre pontos, linhas e áreas para ver o valor, o IC 95% e o n de cada grupo |
| **Botões acima do gráfico** (P1b, P2b, P3) | Trocam a medida ou o corte mostrado (por exemplo, letalidade ou valor faturado no mapa do P3) | Clique; o botão escuro é a vista atual |
| **Caixa "Outros fatores"** (P5, P6) | Os demais cortes (sexo, faixa etária, raça/cor, tipo de angioplastia, polifarmácia prévia), todos lado a lado e na mesma escala | Clique em **+** para abrir e em **−** para fechar; a região continua em destaque acima |
| **Chave abaixo de cada gráfico** | O que cada marca significa: ponto, traço do intervalo de confiança, total, "n<10" | — |
| **Botão "Como ler este gráfico"** | Gaveta lateral com quem está incluído, a ressalva que muda a leitura e a **tabela completa** de números do gráfico | Esc fecha a gaveta |
| **Ato 4** | Implicações para pacientes, serviços e SUS; o que estes dados não mostram; próximos passos | — |
| **Rodapé** | Links para a [narrativa](https://romulorcruz.github.io/CardioNexus/narrativa.html), a página [Sobre os dados](https://romulorcruz.github.io/CardioNexus/metodo.html) e o [pôster em PDF](https://romulorcruz.github.io/CardioNexus/poster/CardioNexus_poster_A0.pdf); versão que está no ar | — |

A página **Sobre os dados** reúne o PICOT, a montagem da coorte, os códigos SIGTAP/APAC, a análise estatística e as sensibilidades, a proteção de dados, as limitações e as referências. O plano analítico completo está em [`docs/METODO.md`](docs/METODO.md).

**Quatro regras de leitura que valem para todo o painel:**

- **"n<10"** = grupo com menos de 10 pessoas; não é mostrado, para proteger a privacidade. Regiões ou categorias suprimidas aparecem citadas numa nota, não como gráfico vazio.
- **Sem registro no CEAF não é sem tratamento:** o CEAF não capta Atenção Básica, Farmácia Popular nem farmácia privada.
- **Volume e proporção na coorte, nunca incidência:** a Nexus não representa a população brasileira.
- **Letalidade é só no hospital:** a base não está ligada ao SIM, então mortes depois da alta não aparecem.

## Autores

Equipe CardioNexus, Time 12 do Study-a-thon RWE Brasil 2026.

- **Rômulo Emanuel Rabelo Cruz** — Ilum Escola de Ciência, Centro Nacional de Pesquisa em Energia e Materiais (CNPEM), Campinas, SP, Brasil
- **Letícia Emanuelle Rabelo Cruz** — Escola de Medicina, Universidade Tiradentes (UNIT), Aracaju, SE, Brasil
- **Vitória Marinho Moreira** — Centro Universitário São Camilo, São Paulo, SP, Brasil

Agradecimentos à organização do evento (Dasa), aos apoiadores (ABSS, Precision Data e Myralis) e à equipe de mentoria.

## Pergunta

Entre adultos do SUS com doença isquêmica do coração (CID-10 I20–I25), como variam o volume e o valor faturado das internações, a letalidade intra-hospitalar e o registro de medicamentos após a alta entre regiões, grupos de raça/cor, sexo e idade?

O foco é a continuidade do cuidado depois de uma angioplastia coronariana (ICP): a proporção de pacientes sem APAC de clopidogrel no Componente Especializado da Assistência Farmacêutica (CEAF) nos 3 meses após a alta. O estudo é **descritivo**: nenhuma diferença entre grupos é lida como efeito causal.

## Dados

A coorte **Nexus Cardiometabólico** liga, de forma determinística e no nível do paciente, o Sistema de Informações Hospitalares (SIH/SUS) e o Sistema de Informações Ambulatoriais (SIA/SUS), de 2022 a 2025. Foi preparada pela Precision Data a partir de dados públicos do DATASUS, já desidentificada.

- Os arquivos da base **não estão aqui e não podem ser redistribuídos** (Termos de Uso de Dados do evento).
- Para reproduzir a análise, coloque os arquivos recebidos em `data/raw/` (`pacientes.parquet`, `eventos_2022.parquet` … `eventos_2025.parquet`, `peso_altura.parquet`). A pasta `data/` é ignorada pelo Git.

Cite a fonte dos dados como: Oliveira JCB, Sarmento TTR, Rocha DMUP, et al. Nexus: A Deterministic Linkage Framework for Constructing Longitudinal Real-World Data in Brazil's Public Health System. *Pharmacoepidemiol Drug Saf*. 2026;35(6):e70391. doi:10.1002/pds.70391

## Como rodar

Requer Python 3.11+ e [`uv`](https://docs.astral.sh/uv/).

```bash
uv run --with-requirements requirements.txt python run_pipeline.py
```

O pipeline tem seis camadas, cada uma em `src/`:

| Camada | Módulo | O que faz |
|---|---|---|
| 1 · Coorte | `src/cohort/build.py` | Monta o universo I20–I25, as internações (uma linha por `atendimento_id`) e a subcoorte pós-alta |
| 2 · Métricas | `src/metrics/` | Proporções com IC 95% de Wilson, taxas com IC de Poisson exato, mediana e IQR, padronização direta |
| 3 · Proteção | `src/disclosure/supressao.py` | Suprime toda célula com `n < 10` e aplica supressão complementar |
| 4 · Dashboard | `src/dashboard/` | Gera o HTML autocontido e confere cada gráfico contra a tabela agregada de origem |
| 5 · Site | `src/publicacao.py`, `publicar_site.py` | Monta o site estático (dashboard, narrativa, método e pôster em PDF; sem download das tabelas) |
| 6 · Pôster | `src/poster/`, `poster/*.json` | Gera o pôster A0 sobre o template do evento (não incluído aqui), com os números lidos das tabelas agregadas |

As saídas vão para `outputs/`, também fora do Git.

## Proteção de dados

- Só saem do pipeline **tabelas agregadas**.
- Toda célula com numerador, denominador ou complemento abaixo de 10 é suprimida. Quando uma única célula de um grupo é suprimida, a menor das restantes também é, para impedir o cálculo por subtração.
- Qualquer tentativa de reidentificação é proibida.

## Disponibilidade de dados e ética

- Os dados são secundários, públicos na origem (DATASUS) e desidentificados pela Precision Data antes da entrega aos participantes do evento.
- Os arquivos da base Nexus Cardiometabólico não são redistribuídos, conforme os Termos de Uso de Dados v1.0 do conjunto. O acesso é pedido à Precision Data ([precisiondata.ai](https://www.precisiondata.ai/dados/studyathon-dasa-2026.html)).
- Só tabelas agregadas saem do pipeline, com supressão de células com menos de 10 pessoas e supressão complementar.
- É proibida qualquer tentativa de reidentificação, inclusive por cruzamento com fontes externas (edital do Study-a-thon, item 8.3).
- Por usar apenas dados secundários desidentificados e divulgar só resultados agregados, o estudo enquadra-se no parágrafo único do art. 1º da Resolução CNS nº 510/2016, que dispensa o registro e a avaliação pelo sistema CEP/Conep.

## Limitações

1. A APAC do CEAF registra dispensação, não adesão, e não capta a Atenção Básica, o Farmácia Popular nem a farmácia privada.
2. O óbito observado é só intra-hospitalar: a base não está ligada ao SIM.
3. O critério de entrada da Nexus (registro na alta complexidade do SIA e no SIH) concentra a coorte no Sudeste e em serviços especializados; diferenças entre regiões também refletem esse recorte, e não só desigualdade assistencial.
4. Os últimos meses de 2025 podem estar incompletos na origem.
5. A Nexus não é a população brasileira: reúne quem tem registro na alta complexidade do SIA e no SIH. Os resultados são volume e proporção na coorte, nunca incidência.

## Estrutura

```
src/          pipeline (coorte, métricas, supressão, dashboard, site)
dashboard/    conteúdo e plano dos painéis
design/       design system: tokens, estilo Matplotlib, fontes, logo, malha das UFs
poster/       pôster científico: textos, números citados, gráficos e referências
docs/         plano analítico
```

## Citação e licença

- Para citar este projeto, use o arquivo [`CITATION.cff`](CITATION.cff).
- **Código:** licença MIT ([`LICENSE`](LICENSE)).
- **Textos, figuras e design system** (exceto as fontes): CC BY 4.0 ([`LICENSES/CC-BY-4.0.txt`](LICENSES/CC-BY-4.0.txt)).
- **Fontes tipográficas:** SIL Open Font License 1.1, cada uma com a sua licença em `design/fonts/`.
- **Dados:** não incluídos e não cobertos por estas licenças; seguem os Termos de Uso de Dados da Precision Data.
- Componentes de terceiros e créditos estão em [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
