---
title: SI-11 · Plano Analítico da Rota A (fonte única de verdade operacional)
type: supporting_information
hypothesis: D1, D2, H3, H8, H9 (núcleo) · H1/H2, H4, H6 (arquivado)
status: núcleo
version: 1.2
updated: 2026-12-07
author: Equipe CardioNexus
---

# Supporting Information 11 — Plano Analítico da Rota A

> **Fonte única de verdade operacional** para o pipeline `src/`, para o dashboard e para os textos das Entregas A e B. Não contém contagens: números só existem em `outputs/` (local, fora do Git até validação) e em `wiki/secrets/`.

## 0. Autoridade (quem decide o quê)
| Questão | Fonte que decide | Observação |
|---|---|---|
| **Números** (contagens, proporções, IC, medianas) | `outputs/agregados/*.csv`, gerados por `run_pipeline.py` e conferidos por `src/dashboard/validar.py` | Nenhum texto cria número: só reproduz um CSV |
| **Definições do método** (PICOT, denominadores, códigos, janelas, métricas, supressão, limitações) | **Este documento** | Vale sobre `SI_00`–`SI_10`, `AGENTS.md`, `dashboard/README.md` e conceitos da wiki |
| **Execução das definições** | `src/config.py` (datas, códigos) e `src/` | Deve coincidir com este documento; divergência é erro de documentação ou de código, a corrigir |
| **Escopo, segurança, terminologia e prazos** | `AGENTS.md` | Não repete definições daqui |
| **Textos e visual** | Entregas A e B, `dashboard/paineis.yaml`, `design/README.md` | Derivados: em divergência, corrigem-se para seguir as linhas acima |

Mapa completo dos documentos e do papel de cada um: `docs/MAPA_DOCUMENTACAO.md`.

## 1. Pergunta estruturada (PICOT exigido pelo edital, em leitura descritiva)
| Elemento | Definição |
|---|---|
| **P** | Adultos (≥ 18 anos) da coorte Nexus Cardiometabólico com doença isquêmica do coração (`teve_i20_i25 = true`, `criterio_mesmo_grupo = true`), SUS, 2022–2025 |
| **I** (exposição/estrato de interesse) | Estratos de território (região/UF de residência), sexo, faixa etária, raça/cor e ano; após angioplastia, também tipo de angioplastia, polifarmácia prévia no CEAF e deslocamento intermunicipal |
| **C** | Comparação entre estratos (sem grupo "não tratado") |
| **O** | Volume de internações, diárias, UTI, valor faturado da AIH (com vs. sem angioplastia), letalidade intra-hospitalar, registro e persistência de APAC pós-alta (3, 6 e 12 meses), deslocamento para internação |
| **T** | 2022–2025 (internações); seguimento pós-alta até 12/2025 (sensibilidade 09/2025) |

Natureza: **descritiva**. Nenhuma estimativa é interpretada como efeito causal.

### 1.1 Mapa das entregas
| Entrega | Recorte | Título | PICOT |
|---|---|---|---|
| **Projeto** (dashboard, documentação) | Rota A completa (`D1`, `D2`, `H3`, `H8`, `H9`); camada exploratória `X.a`/`X.b` arquivada | *Evidência de Mundo Real em Doença Isquêmica do Coração no SUS (2022–2025): Carga Hospitalar, Desigualdades Regionais e Trajetórias Assistenciais Longitudinais na Coorte Nexus* | Tabela acima |
| **Entrega A · Evidência** | Pergunta **H8** (subcoorte pós-ICP) | Título oficial do projeto, com subtítulo específico: *Desigualdade regional no registro de clopidogrel após angioplastia coronariana no SUS (2022–2025)* | **P** sobreviventes à alta de internação isquêmica com angioplastia; **I** região de residência (e, secundariamente, raça/cor, sexo, idade, tipo de angioplastia, deslocamento intermunicipal); **C** Sudeste (e brancos, homens, 18–49 anos, angioplastia primária, mesmo município); **O** nenhuma APAC de clopidogrel do mês da alta até +3 meses (`H8.a`), persistência aos 3/6/12 meses (`H8.c`) e lacuna por deslocamento (`H8.d`); **T** 3, 6 e 12 meses após a alta, seguimento até 12/2025 (sens. 09/2025). `D1` (incluindo ponte ICP) e `D2` entram como contexto |
| **Entrega B · Retrato** | Rota A completa | Título oficial | Tabela acima; narrativa de 1 página + dashboard |

## 2. Universo e tabelas analíticas
**Universo de pacientes (`U`):** `pacientes` com `teve_i20_i25 = true`, `criterio_mesmo_grupo = true` e `idade_indice ≥ 18`.

**Tabela de internações (`AIH`):** linhas `base = 'sih_sp'` dos pacientes de `U`, agrupadas por `atendimento_id` (uma linha por AIH). Campos constantes por AIH (verificado): `cidpri`, `morte`, `val_tot_internacao`, `qt_diarias`, `qt_diarias_uti`, `sp_procrea`, datas. Derivados: `adm = min(dt_atend)`, `alta = max(dt_saida_inter)`, `obito = morte LIKE 'Com%'`, `uti = qt_diarias_uti > 0`, `angio = sp_procrea ∈ ANGIO`, `idade_aih = ano(adm) − ano_nascimento`.

**Internação isquêmica:** AIH com `grupo_cardiometabolico = 'I20-I25'` (ou seja, `cidpri` em I20–I25). Subtipos: **aguda** `I20–I24`; **crônica** `I25`.

**Códigos:**
| Item | Códigos |
|---|---|
| `ANGIO` (angioplastia coronariana, `sp_procrea`) | `0406030014`, `0406030022`, `0406030030`, `0406030049` (primária), `0406030065`, `0406030073` |
| Clopidogrel (`sia_am`, `proc_id`) | `0604330022` |
| Atorvastatina (`sia_am`, `proc_id`) | `0604360010` (10 mg), `0604360029` (20 mg), `0604360037` (40 mg), `0604360045` (80 mg) |

**Meses:** SIA medido em meses de competência (`ano*12 + mês`); a alta do SIH é convertida para o mês correspondente.

## 3. Dois denominadores aninhados
| Denominador | Definição | Usado em |
|---|---|---|
| **Coorte completa (paciente)** | Todos os pacientes de `U` (inclui quem não tem internação isquêmica no SIH) | H3 perfil; H9 composição |
| **Internações isquêmicas (AIH)** | Todas as AIH isquêmicas dos pacientes de `U`, **incluindo óbitos** | D1, D2 (por AIH), H9 deslocamento |
| **Índice (paciente)** | 1ª AIH isquêmica do paciente | D2 (por paciente) |
| **Subcoorte pós-alta** | 1ª AIH **aguda** (`I20–I24`), alta viva, **alta ≤ 31/08/2025** (janela de 3 meses termina até 11/2025; seguimento até 31/12/2025). Sensibilidade: alta ≤ 31/05/2025, seguimento até 30/09/2025 | H9 acesso à APAC; camada CEAF |
| **Subcoorte pós-ICP** | 1ª AIH isquêmica **com angioplastia**, alta viva, mesma regra de datas | H8 |

**Janela de marco:** do mês da alta até o mês da alta + 3. **Usuário prevalente:** APAC do fármaco em mês anterior ao da admissão-índice.

## 4. Métricas (contrato `Métrica × Unidade × Denominador × Estimador`)
| ID | Métrica | Unidade | Denominador | Estimador / IC |
|---|---|---|---|---|
| D1.a | Volume de internações isquêmicas por ano e por subtipo | AIH | AIH | contagem |
| D1.b | Permanência (diárias) | AIH | AIH | mediana (IQR) |
| D1.c | Uso de UTI | AIH | AIH | proporção, IC Wilson 95% |
| D1.d | **Valor faturado da AIH (tabela SUS)** | AIH | AIH | mediana (IQR), em R$ |
| D1.e | **Ponte ICP no panorama**: fração de AIHs com ICP e valor faturado mediano com vs. sem ICP | AIH | AIH | proporção (Wilson) e mediana (IQR) |
| D2.a | Letalidade intra-hospitalar | AIH | AIH | bruta (Wilson) e **padronizada** (§5) |
| D2.b | Letalidade na internação-índice | paciente | índice | bruta (Wilson) |
| H3.a | Perfil: sexo, faixa etária, raça/cor (com "Sem informação") | paciente | coorte completa | proporção (Wilson) |
| H3.b | Multimorbidade: diabetes (`teve_e10_e14`), hipertensão (`teve_i10_i15`), outras cardíacas (`teve_i30_i52`), cerebrovascular (`teve_i60_i69`), arterial (`teve_i70_i79`) | paciente | coorte completa | proporção (Wilson); rotulado "2022–2025, inclui período após o 1º evento" |
| H3.c | Polifarmácia especializada: nº de procedimentos distintos de medicamento na `sia_am` (0, 1, 2–4, ≥ 5) | paciente | coorte completa | proporção |
| H9.a | Distribuição por região de residência | paciente | coorte completa | proporção |
| H9.b | Deslocamento interestadual (UF do hospital ≠ UF de residência) e intermunicipal (nome normalizado de município + UF diferentes) | AIH | AIH | proporção (Wilson) |
| H9.c | Fluxo região de residência → região do hospital | AIH | AIH | matriz de proporções por linha |
| H9.d | APAC de clopidogrel / de atorvastatina na janela de marco | paciente | subcoorte pós-alta | proporção (Wilson) |
| H8.a | **Sem** APAC de clopidogrel na janela após angioplastia | paciente | subcoorte pós-ICP | proporção (Wilson); sensibilidade: excluindo usuários prevalentes |
| H8.b | Idem, estratificado por **polifarmácia prévia no CEAF** (nº de `proc_id` distintos na `sia_am` em meses anteriores ao mês da admissão-índice: `Nenhum`, `1`, `2–4`, `5 ou mais`) | paciente | subcoorte pós-ICP | proporção (Wilson). Medida antes da internação para evitar circularidade com o próprio clopidogrel pós-alta |
| H8.c | **Persistência em marcos sucessivos (3, 6 e 12 meses)** de clopidogrel no CEAF após alta de ICP: 3m = ≥ 1 APAC em `[m_alta, m_alta+3]`; 6m = 3m **e** ≥ 1 APAC em `[m_alta+4, m_alta+6]`; 12m = 6m **e** ≥ 1 APAC em `[m_alta+10, m_alta+12]` (denominadores aninhados por elegibilidade temporal: principal 3m ≤ 31/08/2025, 6m ≤ 31/05/2025, 12m ≤ 30/11/2024; sens. 3m ≤ 31/05/2025, 6m ≤ 28/02/2025, 12m ≤ 31/08/2024) | paciente | subcoorte pós-ICP elegível ao marco | proporção (Wilson) |
| H8.d | Lacuna de clopidogrel em 3 meses pós-ICP estratificada por **deslocamento intermunicipal** (`Mesmo município` vs. `Outro município`) | paciente | subcoorte pós-ICP | proporção (Wilson) |
| X.a | *(Arquivado)* Reinternação isquêmica **aguda** após a janela, `(1,1)` vs `(1,0)` | — | — | arquivado na v1.2 |
| X.b | *(Arquivado)* Idem por dose máxima de atorvastatina na janela | — | — | arquivado na v1.2 |

**Pessoa-tempo (X):** do mês seguinte ao fim da janela até o mês da 1ª reinternação aguda ou 12/2025 (sens. 09/2025). Óbito hospitalar em reinternação conta como evento da internação em que ocorre; óbito extra-hospitalar não é observável (limitação).

**Estratos padrão:** região de residência (N, NE, CO, SE, S), UF (só onde não suprimir), sexo, faixa etária (`18–49`, `50–59`, `60–69`, `70–79`, `≥ 80`), raça/cor (`Branca`, `Parda`, `Preta`, `Amarela`, `Indígena`, `Sem informação`), ano, subtipo (`I20–I24`, `I25`).

## 5. Padronização direta (D2.a)
- Estratos de padronização: faixa etária (5) × sexo (2), na **idade da AIH**.
- População-padrão: todas as AIH isquêmicas da coorte (pesos `w_k`).
- Taxa padronizada do grupo `g`: `Σ_k w_k · p_gk`; variância `Σ_k w_k² · p_gk(1 − p_gk)/n_gk`; IC 95% normal truncado em [0, 1].
- Estratos `k` vazios no grupo: o grupo não recebe taxa padronizada (marcado como não estimável) em vez de redistribuir pesos.

## 6. Proteção de divulgação (aplicada antes de qualquer saída)
1. **Primária:** suprimir a estimativa quando denominador `< 10`, numerador `< 10` ou (denominador − numerador) `< 10` (evita recuperar a contagem pela proporção). Medianas/IQR suprimidas quando `n < 10`.
2. **Complementar:** em tabelas de contagem com total exibido, se um grupo tiver exatamente uma célula suprimida, suprime-se também a menor célula restante do mesmo grupo.
3. **Cruzamentos:** no máximo dois estratos simultâneos (região × um de sexo, faixa etária, raça/cor, ano ou subtipo). UF só em uma dimensão.
4. A saída pública (`outputs/agregados/`) contém apenas valores pós-supressão e a coluna `suprimido`.

## 7. Contrato das tabelas agregadas (`outputs/agregados/<id>.csv`)
Colunas: `painel, metrica, estrato_1, valor_1, estrato_2, valor_2, numerador, denominador, estimativa, ic_inf, ic_sup, unidade, suprimido, nota`. `numerador`/`denominador` só aparecem quando ≥ 10; para medianas, `estimativa` = mediana e `ic_inf`/`ic_sup` = P25/P75.

## 8. Verificações de qualidade (QA) obrigatórias
- Uma linha por `atendimento_id` na tabela `AIH`; nenhum campo constante com mais de um valor por AIH.
- Somas por estrato reconciliam com o total (antes da supressão).
- Nenhuma célula publicada com numerador, denominador ou complemento `< 10`.
- Sensibilidade de datas (§3) executada e comparada com a principal.
- 2025 sinalizado: volume mensal do último trimestre de 2025 é menor que o dos meses anteriores, compatível com incompletude na origem.

## 9. Limitações (texto obrigatório nas entregas)
1. A `sia_am` registra apenas o **Componente Especializado (CEAF)**: dispensação ≠ adesão; Componente Básico e farmácia privada não aparecem.
2. Óbito observado é apenas **intra-hospitalar** (sem SIM).
3. A camada CEAF tem **confusão por indicação/gravidade**; é exploratória.
4. Últimos meses de 2025 possivelmente **incompletos**.
5. A Nexus **não** é base populacional (linkage concentrado no Sudeste e na alta complexidade): usar "volume/proporção na coorte", nunca "incidência".
6. Sem genótipo, epigenética, exames laboratoriais, tabagismo ou escores de risco.

## 10. Decisões que resolvem inconsistências anteriores
| Ponto | Decisão |
|---|---|
| SI_11 inexistente | Este documento passa a ser a fonte operacional |
| H8 com redação causal (`SI_08`) | Núcleo = proporção sem APAC após ICP; associação com reinternação **não** é feita no núcleo |
| H9 com modelos e SIM/CNES (`SI_09`) | Núcleo descritivo (proporções com IC); SIM/CNES fora de escopo |
| "Marco antes de 12/2025" ambíguo | Alta ≤ 31/08/2025 e seguimento até 31/12/2025; sensibilidade alta ≤ 31/05/2025 e seguimento até 30/09/2025 |
| Unidade de D2 | Por AIH (painel principal, bruta e padronizada) e por paciente na internação-índice (complementar) |
| Mapa de contagens | Mapear apenas razões (letalidade, proporções, mediana de valor), nunca volume |
| Definição de internação | AIH com `cidpri` em I20–I25 dos pacientes de `U`; pacientes sem AIH isquêmica entram só nos denominadores por paciente |
| `proc_id` × `sp_procrea` para ICP | `sp_procrea` (procedimento principal da AIH) |


## 11. Estado de implementação (07/12/2026)
| Métrica | Tabela (`outputs/agregados/`) | Painel | Estado |
|---|---|---|---|
| D1.a | `D1_volume_ano.csv` | P1 | feito |
| D1.b, D1.c, D1.d, D1.e | `D1_valor_permanencia.csv` (+ `K_kpis.csv`) | P1b, K4 | feito (inclui ponte ICP) |
| D2.a | `D2_letalidade_regiao.csv`, `D2_letalidade_perfil.csv`, `H9_uf.csv` | P4, P4b, P3 | feito (bruta e padronizada) |
| D2.b | `D2_letalidade_indice.csv` | texto | feito |
| H3.a | `H3_perfil.csv` | P2 | feito |
| H3.b, H3.c | `H3_morbidade.csv` | P2b | feito |
| H9.a, H9.b | `H9_uf.csv`, `H9_deslocamento.csv` | P3, P3b | feito |
| H9.c | `H9_fluxo.csv` | — | calculado; painel substituído por deslocamento (matriz quase toda na diagonal e suprimida) |
| H9.d | `H9_apac.csv` | P5 | feito |
| H8.a, H8.b | `H8_icp.csv` (`sem_clop`, `sem_clop_novos`, `*_sens`) | P6 | feito |
| H8.c | `H8_persistencia.csv` | P6b | feito |
| H8.d | `H8_deslocamento.csv` | nota em P6 / texto | feito |
| X.a, X.b | — | — | arquivado na v1.2 (não exigido) |

Fora deste plano (não executado nem planejado nesta versão): associação lacuna × reinternação no `H8`, `H7` (pravastatina), `H10`, `Target Trial`, `RERI`, `LightGBM/SHAP`, `SIM`, `CNES`.

## 12. Histórico de versões
| Versão | Data | Mudança |
|---|---|---|
| 1.0 | 2026-12-06 | Plano analítico inicial |
| 1.1 | 2026-12-07 | §0 (autoridade), §1.1 (mapa das entregas), `H8.b` (polifarmácia prévia), §11 (estado de implementação) |
| 1.2 | 2026-12-07 | Arquiva camada exploratória clopidogrel × atorvastatina (`X.a`/`X.b`); adiciona ponte ICP no panorama (`D1.e`), `H8.c` (persistência 3/6/12m) e `H8.d` (deslocamento intermunicipal) |

## Links
[[supporting_info/SI_00_Matriz_de_Hipoteses]] · [[concepts/Estrutura_de_Dados_Nexus_e_Montagem_da_Coorte]] · [[supporting_info/SI_08_H8_Lacuna_Cuidado_Pos_ICP]] · [[supporting_info/SI_09_H9_Equidade_Acesso_Regional]] · [[sources/Benchimol_2015_RECORD_Statement]] · [[sources/Langan_2018_RECORD_PE]] · [[sources/Fu_2021_Pharmacoepidemiology_Biases_Landmark]] · [[sources/Wan_2026_Landmark_Analysis_Limitations]] · [[sources/Sendor_2022_Confounding_Indication_Active_Comparators]] · plano do dashboard: `dashboard/README.md`
