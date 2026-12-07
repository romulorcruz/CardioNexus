# Design System CardioNexus — v0.2

Sistema visual das figuras do **resumo (Entrega A)**, do **dashboard (Entrega B)**, da **narrativa de uma página** e de materiais de apresentação (slides, pôster).

> **Princípio:** tudo o que a página desenha já está na logo. O chanfro de 45°, a trilha com nó de ligação, o pulso de sinal vital e a divisão marinho | carmim viram moldura, marcador de gráfico, divisor e cor de desfecho. Nenhum outro ornamento entra.

| | |
|---|---|
| **Versão** | `0.2.0` (ver `tokens.json → _meta`) |
| **Status** | v0.2 ativa no dashboard (`src/dashboard/build.py`, `graficos.py`) e no pôster (`poster/README.md`) |
| **Autoria** | Equipe CardioNexus |

Toda figura usa **somente dados agregados com supressão `n < 10`** (primária e complementar). Inspiração estética apenas: não usar logo, nome ou identidade visual de terceiros.

---

## Sumário

1. [Arquivos](#1-arquivos)
2. [Gramática da logo](#2-gramática-da-logo)
3. [Cor](#3-cor)
4. [Tipografia](#4-tipografia)
5. [Forma, espaço e layout](#5-forma-espaço-e-layout)
6. [Componentes](#6-componentes)
7. [Gráficos](#7-gráficos)
8. [Implementação por ferramenta](#8-implementação-por-ferramenta)
9. [Fluxo de trabalho local](#9-fluxo-de-trabalho-local)
10. [Acessibilidade](#10-acessibilidade)
11. [O que não fazer](#11-o-que-não-fazer)
12. [Governança, decisões pendentes e histórico](#12-governança-decisões-pendentes-e-histórico)

---

## 1. Arquivos

| Arquivo | Papel |
|---|---|
| [`tokens.json`](tokens.json) | **Fonte única de verdade**: cor, papéis, tipografia, forma, layout, rodapé |
| [`cardionexus.mplstyle`](cardionexus.mplstyle) | Estilo Matplotlib; aplicado **por último**, sobre SciencePlots |
| [`../src/viz/style.py`](../src/viz/style.py) | `aplicar_estilo()`, `registrar_fontes()`, `formatador_br()`, `rodape()` |
| [`../src/dashboard/build.py`](../src/dashboard/build.py) · [`graficos.py`](../src/dashboard/graficos.py) | CSS do dashboard e gráficos Plotly, ambos lendo `tokens.json` |
| [`fonts/`](fonts/) | Inter, Montserrat e IBM Plex Mono (TTF para Matplotlib, WOFF2 para web), SIL OFL 1.1 |
| [`logo/`](logo/) | Logo completa e símbolo isolado, fundo transparente |
| [`geo/br_uf.json`](geo/br_uf.json) | Malha das UFs para o mapa coroplético |
| [`preview_sintetico.py`](preview_sintetico.py) / [`.png`](preview_sintetico.png) | Teste visual dos gráficos Matplotlib com dados sintéticos |

Uso mínimo em Python:

```python
from src.viz.style import aplicar_estilo, formatador_br, rodape
T = aplicar_estilo()   # registra todas as fontes de design/fonts + ["science", "no-latex", cardionexus.mplstyle]
carmim = T["roles"]["paciente"]["color"]
rampa_desfecho = T["sequential"]["crimson"]
```

---

## 2. Gramática da logo

Quatro motivos, extraídos do desenho da logo. Cada um tem **função fixa**; nenhum aparece só para enfeitar.

| Motivo | De onde vem | Função | Onde usar | Nunca |
|---|---|---|---|---|
| **Chanfro 45°** | O contorno do coração é poligonal, com cantos cortados | Delimitar | Moldura, selo, ladrilho de mapa, amostra de cor | Arredondar canto; chanfrar os quatro cantos |
| **Trilha + nó** | As linhas de circuito terminam em nós vazados ou cheios | Ligar e marcar | Marcador de gráfico, divisor de cabeçalho, navegação, KPI | Curvas; ângulos fora de 0°, 45° e 90° |
| **Pulso** | O traço de ECG que atravessa o coração | Assinar | Topo do dashboard, capa do pôster, abertura de slides | Usar como fundo repetido ou dentro de gráfico |
| **Divisão marinho \| carmim** | Metade esquerda marinho, metade direita carmim | Dar sentido à cor | Papéis semânticos (§3.1) | Usar o carmim para identificar uma categoria |

**Nó vazado × nó cheio.** O nó vazado é um ponto de dado comum ou uma série de contexto. O nó cheio é o último valor válido, o valor em destaque ou a estimativa padronizada. Essa distinção vale em todos os gráficos e componentes.

**Pulso com dado real.** Sempre que possível, o pulso do topo é desenhado a partir de uma série agregada real (por exemplo, o volume anual), e não como ECG decorativo. A curva decorativa é aceita apenas na capa.

---

## 3. Cor

### 3.1 Papéis semânticos (novo na v0.2)

A cor é atribuída pelo **papel do dado**, herdado da divisão da logo.

| Papel | Token | Hex | Significa | Exemplos |
|---|---|---|---|---|
| **Sistema** | `roles.sistema` | `#0C2D52` marinho | Estrutura e carga do serviço | Texto, eixos fortes, volume de internações, valor faturado da AIH, fluxo residência → hospital |
| **Dado** | `roles.dado` | `#00959F` petróleo | Processo e magnitude neutra | Série única, registro de APAC no CEAF, mapas de proporção |
| **Paciente** | `roles.paciente` | `#CF1F4A` carmim | O que acontece com a pessoa | Letalidade intra-hospitalar, reinternação aguda, ICP sem APAC de clopidogrel, achado-foco |

**Proporção de área (orientação).** Branco 72 · marinho 16 · petróleo 8 · carmim 4. O carmim funciona porque é escasso: no máximo **um achado-foco por seção** e **um número carmim por linha de KPIs** (exceto quando todos os KPIs da linha são desfechos).

### 3.2 Superfícies e texto

| | Claro | Escuro |
|---|---|---|
| Fundo | `#FFFFFF` | `#0F1720` |
| Painel recuado | `#F5F8FB` (dashboard) · `#F3F6F9` (exploração) | `#16212D` |
| Borda / grade | `#E3E8EE` / `#E9EEF3` · filete v0.2 `#D5DDE5` | `#26333F` / `#1F2B37` |
| Texto primário / secundário / discreto | `#0C2D52` / `#4F6275` / `#5F6F7F` | `#EAF1F7` / `#A9B8C6` / `#7D8D9C` |

O texto **nunca** usa a cor de uma série; a cor identifica pela marca ao lado. Exceções: o valor do achado-foco e o número de um KPI de desfecho podem usar carmim.

### 3.3 Categórica (identidade) — ordem fixa, nunca ciclar

**Em uso (v0.1)**, `categorical`:

| Slot | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Claro | `#2F5D9E` azul | `#CF1F4A` carmim | `#00959F` petróleo | `#E39B1B` âmbar | `#7A5BC7` violeta | `#5E9E2F` verde |
| Escuro | `#5B8BD0` | `#E8476E` | `#109CA6` | `#CC8E25` | `#9C84E0` | `#6FA83C` |

**Proposta validada (v0.2)**, `categorical`: o carmim sai da paleta categórica e fica reservado ao papel *paciente*.

| Slot | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Claro | `#2F5D9E` azul | `#E39B1B` âmbar | `#00959F` petróleo | `#7A5BC7` violeta | `#5E9E2F` verde |
| Escuro | `#5B8BD0` | `#CC8E25` | `#109CA6` | `#9C84E0` | `#6FA83C` |

Resultado do validador (`dataviz/validate_palette.js`, pares adjacentes):

| Modo | Resultado | Pior par adjacente |
|---|---|---|
| Claro (`#FFFFFF`) | PASS | violeta/petróleo: CVD ΔE 12,1 (deutan); visão normal ΔE 20,1 |
| Escuro (`#0F1720`) | PASS | violeta/petróleo: CVD ΔE 8,2 (deutan); visão normal ΔE 17,8 |

A ordem importa. Azul e petróleo **não podem ser adjacentes**: na ordem azul, petróleo, âmbar… o modo escuro falha (ΔE de visão normal 10,2).

**Regras (valem para as duas versões):**
- Teto all-pairs (dispersão, mapa categórico, small multiples onde todas as cores se encontram): **3 slots no claro, 2 no escuro**. Acima disso, agrupar em "Outras" ou facetar.
- **Âmbar abaixo de 3:1 no claro (2,34:1)**: exige rótulo direto ou tabela.
- Uma categoria a mais nunca gera cor nova: vira "Outras" ou small multiples.

### 3.4 Entidades com cor fixa

| Dimensão | v0.1 (`entidades`, em uso) | v0.2 (`entidades`) |
|---|---|---|
| Região | Sudeste azul · Nordeste carmim · Sul petróleo · Centro-Oeste âmbar · Norte violeta | Sudeste azul · Nordeste âmbar · Sul petróleo · Centro-Oeste violeta · Norte verde |
| Sexo | Masculino azul · Feminino petróleo | igual |
| CID | I25 azul · I20–I24 carmim | I25 azul · I20–I24 âmbar |

Um filtro que reduz o número de séries **não repinta** as restantes.

### 3.5 Sequencial (magnitude)

| Rampa | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | Uso |
|---|---|---|---|---|---|---|---|---|---|
| **Petróleo** | `#DDF2F3` | `#B3E1E4` | `#7FCBD0` | `#3FB0B8` | `#00959F` | `#0A7680` | `#0D5961` | `#0C3E45` | Proporção, volume, cobertura |
| **Carmim** (v0.2) | `#FBE4EA` | `#F6C3D0` | `#EE97AC` | `#E2678A` | `#CF1F4A` | `#AE183E` | `#8A1332` | `#640E25` | **Só desfecho** (ex.: letalidade por UF) |

- Contínuo (mapa, heatmap): 100–800. Ordinal (faixas ordenadas): começar em 400, porque o 300 fica abaixo de 2:1 no fundo claro.
- Texto sobre as células: branco sobre 500–800 e marinho sobre 100–400.

### 3.6 Divergente (polaridade) — azul ↔ carmim

`#1E4A85 #4F7BBF #9DB8DE` · neutro `#EEF1F4` (escuro `#2C3640`) · `#F0A3B5 #DE5577 #B0173F`

Uso típico: razão observado/esperado, com o neutro em 1. Mesmo número de passos por braço; nunca matiz no ponto médio; nunca arco-íris.

### 3.7 Status (reservado)

good `#0AAC23` · warning `#FBB315` · serious `#F18A59` · critical `#DC3C3D`. **Sempre com ícone e rótulo**, nunca como série. Num retrato descritivo raramente é necessário, e nunca deve marcar a "pior região".

### 3.8 Estados especiais

| Estado | Tratamento |
|---|---|
| Suprimido (`n < 10`) | Hachura `////` fina na linha de base (4% do eixo), borda `#9AA8B6`, rótulo "n<10". Em ladrilho de mapa, o ladrilho inteiro fica hachurado. **Nunca** proporcional a um valor, nunca zero, nunca interpolado |
| Sem informação | Categoria visível em `#B8C2CC` (ex.: raça/cor) |
| 2025 possivelmente incompleto | Trecho tracejado, opacidade 0,45–0,5, nó vazado, nota explicativa |
| Bruta × padronizada | Bruta: nó vazado cinza (`#8C9AA8`); padronizada: nó cheio marinho ou slot 1 |
| Contexto (v0.2) | Trilha `#AEB9C4`, nó `#8C9AA8`. Só o que o título afirma ganha cor |

---

## 4. Tipografia

### 4.1 Três vozes (v0.2)

| Voz | Família | Peso | Uso |
|---|---|---|---|
| **Marca** | Montserrat | 700 (600 opcional) | Título de achado em uma frase, número-herói, título de seção, capa. Repete a geometria do nome na logo |
| **Leitura** | Inter | 400 / 600 | Texto corrido, notas, limitações, perguntas de cada painel |
| **Dado** | IBM Plex Mono | 400 / 500 / 600 | Códigos (`I20–I25`, `sia_am`), `n`, unidades, eixos, legendas, rodapé, metadados e numeração de seção. É a voz técnica, de IA |

Uma voz nunca faz o trabalho da outra. Plex Mono não entra em texto corrido, e Montserrat não entra em eixo.

Fallback: Montserrat → Inter → Segoe UI → Arial; Inter → Segoe UI → Arial → DejaVu Sans; Plex Mono → Consolas → Courier New → DejaVu Sans Mono.

### 4.2 Escalas

| Papel | Figura de coluna (pt) | Dashboard (px, v0.2) | Pôster A0 (pt) |
|---|---|---|---|
| Número-herói / título principal | 28 | 44 (topo) · 40 (KPI) | 96 |
| Título de seção | — | 26 | 48 |
| Título de achado | 9 | 20 | 36 |
| Título de gráfico | 9 | 17 | — |
| Texto | 8 | 15 · 13,5 (secundário) | 28 |
| Rótulo mono (eixo, legenda, código) | 7 | 12 | 22 |
| Nota / rodapé mono | 5,5–6,5 | 11 | 18 |

Números-herói usam algarismos tabulares (`font-variant-numeric: tabular-nums`). Títulos usam `text-wrap: balance` e espaçamento entre letras −0,01 a −0,02 em.

**Formato pt-BR:** vírgula decimal, ponto de milhar (`formatador_br()`), "R$", "mil"/"mi"; datas `mmm/aaaa`.

---

## 5. Forma, espaço e layout

### 5.1 Chanfro

- Ângulo de **45°**, sempre nos cantos **superior esquerdo e inferior direito**, como no contorno da logo.
- Tamanho: selo 6 px · moldura padrão 14 px · bloco de achado 18 px (`shape.chamfer`).
- **Raio de canto 0 em tudo.** Isso inclui barras do Plotly (`cornerradius=0`), botões e campos.

### 5.2 Traço e nó

| Elemento | Espessura |
|---|---|
| Filete de moldura e divisor | 1,5 px |
| Moldura de achado-foco | 2 px, carmim |
| Trilha de gráfico | 2,5 px (contexto 2,2 px) |
| Pulso | 3 px |

Nó: raio 4,5 px (dado), 6 px (destaque) ou 6,5 px (terminal de pirulito), com anel de 2,5 px. O nó vazado é preenchido com a cor da superfície, não é transparente.

### 5.3 Espaço vazado

- Espaçamento em múltiplos de 4 px: `4 8 12 16 24 32 48 56 72 88`.
- **88 px entre seções.** O vazio é parte da identidade: dá conforto visual e leitura moderna.
- Conteúdo com até 1160 px de largura e cabeçalho de seção em duas colunas: rótulo mono de 220 px e conteúdo.
- Grade de pontos de fundo: passo 24 px, raio 1 px, `rgba(12,45,82,.09)`. Fica no fundo da página e do pôster, **nunca dentro de um gráfico**.

### 5.4 Figuras

- Larguras de **8,5 cm** (1 coluna) e **17,5 cm** (2 colunas). PNG a 300 dpi; PDF ou SVG com fonte embutida.
- Em painéis múltiplos de 17,5 cm, títulos curtos (o teste mostrou colisão a 10 pt).

---

## 6. Componentes

Todos estão implementados no dashboard (`src/dashboard/build.py`).

| Componente | Anatomia | Regras |
|---|---|---|
| **Cabeçalho de seção** | Nó + número e nome em mono (`01 · motivos`) na coluna de 220 px; título Montserrat e uma frase de apoio | A numeração existe porque as seções têm ordem de leitura |
| **Moldura** | Chanfro padrão, filete 1,5 px `#D5DDE5`, fundo branco | Substitui o cartão arredondado com sombra. **Sem sombra** |
| **Bloco de achado** | Linha mono com código do painel (`P6`) + trilha + selo; título em uma frase; frase de apoio; gráfico; rodapé mono tracejado com fonte e ressalva | O título é o achado, não o nome do gráfico |
| **Achado-foco** | O bloco de achado com moldura carmim de 2 px e código em carmim | No máximo um por seção. É o que a banca deve lembrar |
| **Selo** | Mono caixa-alta 10,5 px, barra lateral de 2 px, chanfro de 6 px | `núcleo` em petróleo; `exploratório` em âmbar escuro (`#8A5A00` sobre `#FDF3E1`) |
| **KPI em trilha** | Número Montserrat 40 px solto, rótulo Inter, contexto mono (IC, período, unidade); trilha vertical à esquerda com nó no topo | Nó vazado para sistema; trilha e nó cheio carmim para desfecho. Sem caixa |
| **Navegação em circuito** | Nós ligados por trilhas; seção atual e anteriores em marinho cheio | Substitui as pílulas arredondadas |
| **Nota lateral** | Nó vazado + texto Inter 13 px após filete | Limitações ficam visíveis ao lado do achado, não escondidas no rodapé |
| **Pulso de topo** | SVG de largura total, marinho → petróleo → carmim, nó vazado no início e cheio no fim | Um por página |

CSS de referência da moldura chanfrada com filete (o `clip-path` corta a borda, por isso a moldura usa duas camadas):

```css
.frame{position:relative;isolation:isolate}
.frame::before,.frame::after{content:"";position:absolute;z-index:-1}
.frame::before{inset:0;background:var(--fc,#D5DDE5);
  clip-path:polygon(var(--cut) 0,100% 0,100% calc(100% - var(--cut)),calc(100% - var(--cut)) 100%,0 100%,0 var(--cut))}
.frame::after{inset:1.5px;background:#fff;
  clip-path:polygon(calc(var(--cut) - .6px) 0,100% 0,100% calc(100% - var(--cut) + .6px),calc(100% - var(--cut) + .6px) 100%,0 100%,0 calc(var(--cut) - .6px))}
```

---

## 7. Gráficos

### 7.1 Forma segue a tarefa, e o desenho segue a logo

| Tarefa do dado | Forma v0.2 | Detalhe da marca |
|---|---|---|
| Série temporal | **Linha como trilha** | Nós vazados por ano, nó cheio no último ano completo, rótulo direto ligado por trilha curta. 2025 tracejado |
| Estimativa com incerteza | **IC com nós** | Bruta: trilha e nó vazado cinza; padronizada: trilha e nó cheio marinho |
| Comparação entre categorias | **Pirulito (trilha + terminal)** ou barra de raio 0 | Contexto em cinza; categorias que o título cita em cor; linha de referência (Brasil) tracejada |
| Distribuição territorial | **Coroplético** ou **mapa em ladrilhos chanfrados** | Rampa petróleo para proporção; rampa carmim para desfecho. Ladrilho suprimido hachurado |
| Uma resposta | **Número-herói** | KPI em trilha (§6) |

### 7.2 Regras (resumo; completo no input do subagente)

1. A tarefa do dado escolhe a forma; às vezes a resposta é um número-herói.
2. **Um eixo y**; nada de eixo duplo, pizza, 3D ou gradiente decorativo.
3. **Incerteza sempre visível** (IC 95%).
4. Título = **achado em uma frase**, descritivo; sem "causa", "efeito", "associado a" nem "incidência".
5. Legenda com ≥ 2 séries; rótulo direto quando há ≤ 4; nunca rótulo em todos os pontos.
6. Declarar unidade (AIH × paciente), período, fonte e se a taxa é bruta ou padronizada.
7. Exposição = "registro na APAC (CEAF)"; nunca "tratados".
8. Rodapé obrigatório: `tokens.json → footer`.
9. **Cor só para o que o título afirma**; o resto em cinza de contexto (`special.contexto`).
10. Texto de gráfico em Plex Mono; títulos em Montserrat; rótulo sobre linha de referência com halo branco (`paint-order: stroke`).
11. **Renderizar e olhar** antes de entregar (colisões, cortes, overflow).

---

## 8. Implementação por ferramenta

| Elemento | Dashboard (Plotly + CSS) | Figuras (Matplotlib) | Pôster e capa (SVG / Inkscape) |
|---|---|---|---|
| Chanfro | `clip-path` (§6) em moldura, selo e KPI | `matplotlib.patches.Polygon` no painel | `<path>` com cortes de 45° |
| Raio 0 | `marker.cornerradius=0` nas barras | `bar(..., joinstyle="miter")` | — |
| Nó vazado | `marker=dict(symbol="circle", size=9, color="#FFFFFF", line=dict(color=cor, width=2.5))` | `plot(..., marker="o", mfc="white", mec=cor, mew=2)` | `<circle fill="#fff" stroke-width="2.5">` |
| Nó cheio no fim | traço extra só com o último ponto, `size=12` | `plot(x[-1], y[-1], "o", ms=7, color=cor)` | `<circle fill=cor>` |
| Pirulito | `scatter` com `mode="lines"` por categoria + `scatter` de marcadores | `hlines` + `plot` com marcador | — |
| Mapa em ladrilhos | `scatter` com `marker.symbol="octagon"` em grade fixa de 27 UFs | `Polygon` chanfrado por UF | Ladrilhos desenhados |
| Rampa carmim | `colorscale` a partir de `sequential.crimson` | `LinearSegmentedColormap.from_list` | Preenchimento por faixa |
| Tipografia | `@font-face` em base64 (como `_fontes_css()` faz com Inter) | `registrar_fontes()` registra todo TTF de `design/fonts` | Fontes de `design/fonts` instaladas ou embutidas |
| Pulso | SVG inline gerado da série anual | — | Faixa da capa |

---

## 9. Fluxo de trabalho local

| Tarefa | Como |
|---|---|
| Screenshot da página inteira | Edge headless, com a largura e a altura da página |
| Editar SVG à mão ou ajustar a capa | Inkscape 1.4 (`C:\Program Files\Inkscape\bin\inkscape.com`) |
| Exportar SVG para PDF | `inkscape.com arquivo.svg --export-type=pdf --export-filename=arquivo.pdf` |
| Validar uma paleta categórica | `node validate_palette.js "<hex,...>" --mode light` e de novo com `--mode dark --surface "#0F1720"` (script da skill `dataviz`) |
| Teste dos gráficos Matplotlib | `uv run --with matplotlib --with scienceplots python -I design/preview_sintetico.py . design/preview_sintetico.png` |

Comando de screenshot com o Edge headless:

```powershell
& "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" --headless=new --hide-scrollbars --window-size=1360,5150 --virtual-time-budget=5000 --screenshot="preview.png" "http://127.0.0.1:8766/index.html"
```

---

## 10. Acessibilidade

- Identidade nunca depende só da cor: legenda para ≥ 2 séries, rótulo direto para ≤ 4, tabela de dados por painel.
- O carmim marca desfecho, mas sempre vem com rótulo e número; não é o único sinal.
- Contraste: texto primário e secundário ≥ 4,5:1 sobre o branco. O texto discreto (`#5F6F7F`, 5,2:1 sobre o branco) também passa de 4,5:1 e é a cor dos rótulos de eixo; antes era `#7A8A99` (3,6:1), trocado em 07/12/2026 por falhar no contraste.
- Foco de teclado visível em todo controle; respeitar `prefers-reduced-motion` (o pulso só anima quando permitido).
- Texto alternativo por gráfico; tabela de dados em `<details>`.

---

## 11. O que não fazer

- Cartão com canto arredondado e sombra suave; pílulas arredondadas.
- Degradê decorativo de fundo (o pulso é a única transição de cor permitida).
- Carmim como cor de categoria, de link ou de ícone decorativo.
- Petróleo em tudo (eyebrow, link, borda e selo ao mesmo tempo). Cada cor tem um papel.
- Trilhas curvas ou em ângulos livres; circuito como textura dentro de gráfico.
- Mais de um achado-foco por seção.
- Plex Mono em texto corrido, ou Montserrat em eixo.
- Emoji ou ícone genérico como marcador de seção.

---

## 12. Governança, decisões pendentes e histórico

**Governança**
- Qualquer nova cor passa pelo validador nos dois modos antes de entrar em `tokens.json`.
- Mudança de token incrementa `_meta.version` e é registrada no histórico de versões abaixo.
- Chaves `*_v02` coexistem com as da v0.1 até a migração. A migração do dashboard troca `categorical` → `categorical` e `entidades` → `entidades` em `src/dashboard/graficos.py` e depois remove as chaves antigas.
- Fontes: SIL OFL 1.1 (ver `fonts/*/OFL.txt`). Podem ser redistribuídas com a licença, sem venda isolada.

**Decisões pendentes da equipe**

| # | Decisão | Opções |
|---|---|---|
| D1 | Quando aplicar a v0.2 ao dashboard | Depois do envio de 07/12 (recomendado) ou antes da banca de 08/12 |
| D2 | Quanto de circuito usar no dashboard | Grade de pontos e trilhas na página inteira ou só no topo e no pôster |
| D3 | Barras ou pirulitos nas comparações | Pirulito é mais fiel à logo; barra comunica volume com mais força |
| D4 | Mapa em ladrilhos | Complementar ao coroplético ou substituto. A posição das UFs na grade precisa de revisão |

**Histórico**

| Versão | Data | Mudança |
|---|---|---|
| 0.1.0 | 2026-12 | Tokens, paleta categórica validada, estilo Matplotlib, Inter e Montserrat |
| 0.2.0 | 2026-12-06 | Gramática da logo (chanfro, trilha + nó, pulso, divisão); papéis semânticos de cor; rampa sequencial carmim; paleta categórica sem carmim validada; IBM Plex Mono como voz de dado; escalas de dashboard e pôster; raio 0; componentes e formas de gráfico novos; página de exploração de referência |
