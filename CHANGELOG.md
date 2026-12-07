# Changelog

Mudanças relevantes do CardioNexus, da mais recente para a mais antiga. Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões em [SemVer](https://semver.org/lang/pt-BR/).

Cada versão tem uma tag de mesmo nome no repositório. O rodapé do dashboard publicado mostra a versão que está no ar. Os commits de sincronização (`sync: …`) trazem a linha `Lab-Commit:`, que aponta para o commit de origem no repositório de trabalho.

## [1.1.3] — 07/12/2026

### Alterado
- **Rodapé do dashboard:** fundo azul-claro, com o traçado de ECG apoiado na borda superior; a fonte dos dados aparece como referência (Vancouver, DOI clicável) e Narrativa, Sobre os dados e Pôster viram botões.
- **Narrativa e Sobre os dados:** traçado de ECG sob o título, o mesmo do README.

## [1.1.2] — 07/12/2026

### Corrigido
- **Faixa de números do dashboard:** o marcador de cada número fica centrado na linha vertical; as cinco colunas têm a mesma largura e o número só diminui quando a tela é estreita, sem invadir a coluna vizinha.

### Alterado
- **Pôster:** os endereços do dashboard e do código são clicáveis no PDF (o do código abre o README), com a mesma aparência de antes.
- **README:** logo com versão para o tema escuro, botão "Abrir Dashboard Interativo", atalhos alinhados e traçado de ECG fechando a abertura.

## [1.1.1] — 07/12/2026

### Alterado
- **Site em modo final:** sem a marcação de resultado preliminar e aberto a buscadores.
- **Achados validados:** os títulos dos painéis e os quatro sinais da jornada, com os números conferidos contra as tabelas agregadas, passam a ficar em `dashboard/paineis.yaml`.
- **README:** acesso ao dashboard em destaque, com atalhos para narrativa, sobre os dados e pôster, e a seção "Como usar o dashboard".

### Corrigido
- **Pôster sem link:** o PDF do pôster já ia ao site, mas nenhuma página apontava para ele; agora está no rodapé do dashboard.

## [1.1.0] — 07/12/2026

Mudanças só de visualização no dashboard: números, títulos com achado e método não mudaram.

### Alterado
- **Menos gráficos de barras:** P0 (internações com e sem angioplastia) em rosca; P0b (jornada das pessoas) em funil; P2 (perfil) em barras 100% com idade, sexo e raça/cor ao mesmo tempo; P3b (deslocamento) em halteres; P4b (letalidade por idade e sexo) em linhas.
- **P6:** um mapa por região com dado, lado a lado, em destaque. Sexo, faixa etária, raça/cor, tipo de angioplastia e polifarmácia prévia ficam na caixa "Outros fatores", todos visíveis juntos ao abrir.
- **P5:** só clopidogrel (a comparação com atorvastatina foi arquivada no método v1.2), no mesmo formato do P6.
- **Supressão:** gráficos de pontos não mostram linhas vazias `n<10`; as categorias suprimidas são citadas numa nota acima do gráfico.

### Corrigido
- **Validação:** `validar.py` passa a conferir a rosca, o funil e os gráficos da caixa "Outros fatores" contra as tabelas agregadas.

## [1.0.1] — 07/12/2026

### Corrigido

- **Pôster:** o rodapé das referências dizia "Código e dashboard" com o endereço do repositório. Agora o dashboard (`romulorcruz.github.io/CardioNexus`) e o código (`github.com/romulorcruz/CardioNexus`) têm cada um sua linha, e o texto cabe no cartão.

## [1.0.0] — 07/12/2026

Versão de referência do projeto apresentado no Study-a-thon RWE Brasil 2026 (Time 12).

### Adicionado
- **Autores** no README, com afiliações; os mesmos três autores no `CITATION.cff`, no `LICENSE`, no rodapé do site e no pôster.
- **Licença CC BY 4.0** para textos, figuras e design system (`LICENSES/CC-BY-4.0.txt`), ao lado da MIT para o código.
- **README:** seção "Disponibilidade de dados e ética".
- **THIRD_PARTY_NOTICES:** template e logos do pôster pertencem ao evento e aos apoiadores.

### Alterado
- **Pôster:** autores numerados e uma instituição por linha; o rodapé diz "Código e dashboard".
- **README:** seis camadas no pipeline; a limitação 3 trata do viés de seleção da Nexus.

### Removido
- **Site:** o PPTX do pôster e os intermediários `poster_fatos.json` e `poster_texto.md`; fica só o PDF.

## [1.0.0-rc.3] — 07/12/2026

### Alterado
- **Dashboard:**
  - a narrativa e a página "Sobre os dados" ficam só nos links do rodapé, onde já estavam;
  - a seção "Informações complementares" da rc.2 foi retirada;
  - o cabeçalho continua sem botões.

## [1.0.0-rc.2] — 07/12/2026

### Alterado
- **Dashboard:**
  - o cabeçalho vai direto aos achados;
  - a narrativa ("Ler a história · 2 min") e a página "Sobre os dados" passam para uma seção final, **Informações complementares**.

### Removido
- **Site:** a página "Dados agregados" e o download das tabelas (`dados/*.csv`).

## [1.0.0-rc.1] — 07/12/2026

Candidata à versão de submissão (Entregas A e B do Study-a-thon RWE Brasil 2026).

### Adicionado
- **Pôster A0** (`src/poster/`, `poster/`): gerado sobre o template do evento. Os textos ficam em `conteudo.json`, os números citados em `fatos.json` e os gráficos nativos em `figuras.json`; tudo é lido das tabelas agregadas, sem números digitados à mão. Um validador confere cada valor contra a tabela de origem.
- **Dashboard, Ato 1 em dois gráficos:** funil de **internações** separado do funil de **pessoas**. São dois totais com unidades diferentes.
- **Dashboard, método na própria leitura:** linha "Pergunta do estudo", faixa de achados principais, chaves de leitura e legenda em todos os gráficos.
- **Versão no rodapé** do dashboard e das páginas do site (arquivo `VERSION`).
- `CHANGELOG.md` e tags de versão.

### Alterado
- **Título:** *Doença Isquêmica do Coração no SUS: Carga Hospitalar e Desigualdades Assistenciais (2022–2025)*.
- **Nomes no lugar de códigos CID** em todos os textos e gráficos: "Angina e infarto" (I20–I24) e "Isquêmica crônica" (I25). A coorte passa a ser descrita como "adultos com doença isquêmica do coração (CID-10: I20–I25)".
- **Site:** narrativa, método e dados reescritos para o leitor externo.
- **Publicação:** o GitHub Pages passa a ser publicado só a partir deste repositório.

### Corrigido
- **Dashboard, revisão externa:**
  - botão de vista cortado em telas de 1366 px;
  - rótulos sobrepostos no gráfico de persistência;
  - contradição entre o texto do Ato 2 e a regra de entrada da coorte;
  - diferença entre pessoas e internações agora explicada;
  - siglas AIH, CEAF e ICP definidas na primeira ocorrência;
  - supressão `n < 10` citada no texto do painel em que ocorre.
- **Dashboard, acessibilidade e celular:**
  - contraste do texto secundário elevado para 5,2:1 (`design/tokens.json`);
  - seletores de vista como botões HTML acessíveis por teclado;
  - rótulos quebrados em telas estreitas;
  - tabela de dados do painel sem limite de 60 linhas.
- **Pôster:** a conclusão fala de *registro* de dispensação no CEAF, não de tratamento, e usa o denominador de pessoas.
- **Métricas:** ordem estável das linhas na tabela de fluxo residência → hospital.

## [0.9.0] — 07/12/2026 (manhã)

Primeira versão pública. Inclui:
- pipeline em cinco camadas: coorte, métricas, supressão, dashboard e site;
- dashboard em 4 atos;
- marcos estritos de persistência pós-ICP (3, 6 e 12 meses);
- design system v0.2.

[1.0.1]: https://github.com/romulorcruz/CardioNexus/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/romulorcruz/CardioNexus/compare/v1.0.0-rc.3...v1.0.0
[1.0.0-rc.3]: https://github.com/romulorcruz/CardioNexus/compare/v1.0.0-rc.2...v1.0.0-rc.3
[1.0.0-rc.2]: https://github.com/romulorcruz/CardioNexus/compare/v1.0.0-rc.1...v1.0.0-rc.2
[1.0.0-rc.1]: https://github.com/romulorcruz/CardioNexus/compare/v0.9.0...v1.0.0-rc.1
[0.9.0]: https://github.com/romulorcruz/CardioNexus/releases/tag/v0.9.0
