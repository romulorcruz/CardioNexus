---
title: Plano analítico do CardioNexus
version: 1.0
updated: 2026-12-06
author: Romulo Cruz
---

# Plano analítico do CardioNexus

> **Fonte única de verdade operacional** para o pipeline `src/` e para o dashboard. Não contém contagens: os números só existem nas saídas agregadas geradas localmente pelo pipeline, com supressão de células `n < 10`.

## 1. Pergunta estruturada (PICOT exigido pelo edital, em leitura descritiva)
| Elemento | Definição |
|---|---|
| **P** | Adultos (≥ 18 anos) da coorte Nexus Cardiometabólico com doença isquêmica do coração (`teve_i20_i25 = true`, `criterio_mesmo_grupo = true`), SUS, 2022–2025 |
| **I** (exposição/estrato de interesse) | Estratos de território (região/UF de residência), sexo, faixa etária, raça/cor e ano; na camada CEAF, registro de APAC de clopidogrel com e sem atorvastatina |
| **C** | Comparação entre estratos (sem grupo "não tratado"); na camada CEAF, `(1,0)` apenas clopidogrel |
| **O** | Volume de internações, diárias, UTI, valor faturado da AIH, letalidade intra-hospitalar, registro de APAC após a alta, deslocamento para internação; na camada CEAF, reinternação isquêmica aguda |
| **T** | 2022–2025 (internações); seguimento pós-alta até 12/2025 (sensibilidade 09/2025) |

Natureza: **descritiva**. Nenhuma estimativa é interpretada como efeito causal.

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
| X.a | Reinternação isquêmica **aguda** após a janela, `(1,1)` vs `(1,0)` | paciente | usuários **novos** de clopidogrel na janela, sem evento isquêmico dentro da janela | taxa por 100 pessoas-mês (IC Poisson exato) e proporção |
| X.b | Idem por dose máxima de atorvastatina na janela: `10–20 mg`, `40 mg`, `80 mg` | paciente | idem, braço `(1,1)` | taxa por 100 pessoas-mês |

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

## 10. Decisões operacionais
| Ponto | Decisão |
|---|---|
| Lacuna pós-ICP | Núcleo = proporção sem APAC após ICP, descritiva; associação com reinternação **não** é feita no núcleo |
| Desigualdade regional | Núcleo descritivo (proporções com IC); SIM e CNES fora de escopo |
| Janela de marco | Alta ≤ 31/08/2025 e seguimento até 31/12/2025; sensibilidade alta ≤ 31/05/2025 e seguimento até 30/09/2025 |
| Unidade de D2 | Por AIH (painel principal, bruta e padronizada) e por paciente na internação-índice (complementar) |
| Mapa de contagens | Mapear apenas razões (letalidade, proporções, mediana de valor), nunca volume |
| Definição de internação | AIH com `cidpri` em I20–I25 dos pacientes de `U`; pacientes sem AIH isquêmica entram só nos denominadores por paciente |
| `proc_id` × `sp_procrea` para ICP | `sp_procrea` (procedimento principal da AIH) |

## Referências metodológicas
- Benchimol EI et al. The RECORD statement. *PLoS Med*. 2015. doi:10.1371/journal.pmed.1001885
- Langan SM et al. The RECORD-PE statement. *BMJ*. 2018. doi:10.1136/bmj.k3532
- Fu EL et al. *Clin Kidney J*. 2021. doi:10.1093/ckj/sfaa242
- Sendor R, Stürmer T. *Pharmacoepidemiol Drug Saf*. 2022. doi:10.1002/pds.5407
- Oliveira JCB et al. Nexus: A Deterministic Linkage Framework for Constructing Longitudinal Real-World Data in Brazil's Public Health System. *Pharmacoepidemiol Drug Saf*. 2026;35(6):e70391. doi:10.1002/pds.70391

Plano do dashboard: [`dashboard/README.md`](../dashboard/README.md).
