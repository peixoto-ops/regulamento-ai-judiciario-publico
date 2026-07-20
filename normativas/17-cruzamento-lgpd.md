# Cruzamento Normativo: Res. CNJ 615/2025 × LGPD (Lei 13.709/2018)

> **Propósito:** Identificar interseções, conflitos e complementos entre a Res. CNJ 615/2025 (regulamentação de IA no Judiciário) e a Lei Geral de Proteção de Dados Pessoais (LGPD), fornecendo subsídios para impugnações, auditorias de conformidade e estratégias jurídicas.
> **Data:** 20/jul/2026
> **Status:** ✅ Completo

---

## 1. Hierarquia e Relação Normativa

| Aspecto | Posição |
|:--------|:--------|
| **Hierarquia** | LGPD = Lei federal (norma hierarquicamente superior). Res. 615 = ato infralegal do CNJ. |
| **Âmbito** | LGPD: geral, todos os setores. Res. 615: setorial, Poder Judiciário. |
| **Relação** | A Res. 615 **concretiza e especifica** a LGPD para o contexto de IA no Judiciário. Em caso de conflito literal, prevalece a LGPD. |
| **Cláusula de abertura** | Res. 615, art. 44: "não excluem a aplicação de outras normas do ordenamento jurídico brasileiro". |
| **Referência direta** | A Res. 615 menciona expressamente a LGPD em **pelo menos 15 dispositivos** (arts. 2º, VIII; 4º, XIV-XV; 7º; 12, V; 20, I-II; 22; 26; 27, §2º; 28, §2º; 29, §2º; 30; 33; 37, §2º; 43, §2º; anexo BR8). |

---

## 2. Matriz Dispositivo × Dispositivo

| # | Res. 615 | LGPD | Tipo | Impacto na Impugnação | Nota |
|:-:|:---------|:-----|:----:|:----------------------|:-----|
| 1 | **Art. 2º, VIII** — "proteção de dados pessoais, acesso à informação e segredo de justiça" como fundamento da IA no Judiciário | **Arts. 1º e 2º** — fundamentos e âmbito da LGPD | 🟢 **Interseção** | A Res. 615 eleva a proteção de dados a **fundamento estrutural** da IA judiciária. Qualquer decisão apoiada por sistema de IA que não demonstre conformidade com a LGPD viola o art. 2º, VIII da Res. 615. | A LGPD é _condição de validade_ do uso de IA, não mera recomendação. |
| 2 | **Art. 4º, XIV-XV** — definições de *privacy by design* e *privacy by default* | **Art. 46, §2º** — medidas de segurança desde a concepção | 🟢 **Interseção** | O tribunal deve demonstrar que a IA foi concebida com privacidade desde a origem. Se não houver relatório de *privacy by design*, há violação de ambas as normas. | A Res. 615 dá concretude setorial ao art. 46, §2º da LGPD. |
| 3 | **Art. 4º, XVII** — definição de auditabilidade (capacidade de avaliação de algoritmos, dados e processos) | **Art. 37** — accountability e governança | 🟢 **Interseção** | A Res. 615 explicita o que a LGPD deixa em aberto: a auditabilidade **deve abranger algoritmos, dados e processos**. Exigir a demonstração documental de cada um. | A LGPD exige accountability (art. 37), e a Res. 615 diz o que isso significa para IA. |
| 4 | **Art. 7º** — dados de treinamento: representatividade, anonimização de sigilosos, curadoria | **Art. 5º, III** (definição de dado anonimizado); **Art. 6º, IX** (princípio da não discriminação); **Art. 11** (dados sensíveis) | 🟢 **Interseção** + 🟡 **Complemento** | A Res. 615 exige anonimização obrigatória para dados sigilosos (art. 7º, §2º), mas não exige base legal específica para dados de treinamento. A LGPD, sim. **Oportunidade de impugnação**: exigir demonstração da base legal (art. 7º ou 11 LGPD) para cada dataset de treinamento. | A Res. 615 é menos exigente que a LGPD no aspecto de base legal para treinamento — gap a ser explorado. |
| 5 | **Art. 10, I** — vedação a sistemas que não possibilitem revisão humana | **Art. 20, §1º** — direito de revisão de decisões exclusivamente automatizadas | 🟢 **Interseção** | A LGPD garante revisão de decisões automatizadas. A Res. 615 amplia: vedação absoluta a sistemas **sem possibilidade de revisão humana**. Ambas se reforçam. | A Res. 615 é mais protetiva que a LGPD — veda o que a LGPD apenas condiciona à revisão. |
| 6 | **Art. 10, II** — vedação a valoração de traços de personalidade para predição criminal | **Art. 11, §2º, "e"** — proibição de tratamento de dados sensíveis para perfilamento criminal | 🟢 **Interseção** | Dupla vedação: LGPD + Res. 615. Se houver indício de sistema que perfila para predição criminal, há violação de ambas as normas. | Reforço normativo significativo. A LGPD veda o tratamento; a Res. 615 veda o desenvolvimento e uso. |
| 7 | **Art. 10, III** — vedação a classificação/ranqueamento de pessoas para avaliar plausibilidade de direitos | **Art. 20, §1º** + **Art. 5º, I** (dado pessoal) — revisão de decisões automatizadas | 🟡 **Complemento** | A LGPD regula o direito de revisão. A Res. 615 veda a própria existência do sistema. **Tese**: sistema que ranqueia méritos judiciais viola a Res. 615; se gerar efeitos jurídicos sem supervisão, viola a LGPD. | A Res. 615 cria vedação mais forte que a LGPD (proibição absoluta vs. direito de revisão). |
| 8 | **Art. 14** — Avaliação de Impacto Algorítmico (AIA) obrigatória para alto risco | **Arts. 38-40** — Relatório de Impacto à Proteção de Dados (RIPD) | 🟡 **Complemento** paralelo | Instrumentos análogos, porém com focos distintos: AIA foca em direitos fundamentais e vieses; RIPD foca em privacidade e dados pessoais. **Estratégia**: exigir AMBOS — a AIA (Res. 615) e o RIPD (LGPD). | A existência de um não substitui o outro. Responsabilidade cumulativa do tribunal. |
| 9 | **Art. 17, VII** — alto nível de identificabilidade como critério de reclassificação de risco | **Art. 5º, II** (dado sensível) + **Art. 11** (tratamento de dados sensíveis) | 🟢 **Interseção** | Quanto mais identificável o titular, mais rigorosa a classificação de risco na Res. 615 e mais exigente o regime na LGPD. Alinhamento conceitual. | Útil para argumentar que sistemas com dados sensíveis _devem_ ser alto risco. |
| 10 | **Art. 19, §3º, III** — vedação de uso de dados do Judiciário para treinamento de LLMs | **Art. 7º** (bases legais) + **Art. 11** (dados sensíveis) | 🟠 **Conflito potencial** | A LGPD permite tratamento mediante base legal (consentimento, execução de política pública, etc.). A Res. 615 veda _absolutamente_ o uso de dados para treinamento. **Conflito aparente**: se houver base legal na LGPD, a vedação da Res. 615 pode ser contestada como ultra vires. Por outro lado, a Res. 615 pode ser vista como restrição legítima setorial. | **Ponto de tensão normativa.** A advocacia pode usar a LGPD para questionar a vedação absoluta da Res. 615 quando houver base legal; tribunais podem usar a Res. 615 para recusar compartilhamento. |
| 11 | **Art. 19, §3º, IV** — vedação de uso de LLM privada para dados sigilosos (salvo anonimizados) | **Art. 11, §2º** + **Art. 46** (segurança) | 🟢 **Interseção** | Alinhamento: ambas exigem proteção máxima para dados sensíveis/sigilosos. A Res. 615 especifica o que a LGPD generaliza. Violação → nulidade processual. | **Fundamento direto para anulação de ato processual.** |
| 12 | **Art. 22** — governança de dados: LGPD, LAI, propriedade intelectual, segredo de justiça | **Art. 37** (accountability) + **Art. 50** (boas práticas) | 🟢 **Interseção** | A Res. 615 positiva o dever de governança de dados com referência expressa à LGPD. O tribunal deve demonstrar programa de governança que englobe ambos. | Cláusula de remissão expressa. |
| 13 | **Art. 26, §4º** — coleta apenas de dados estritamente necessários ao treinamento | **Art. 6º, III** (princípio da necessidade/pertinência) + **Art. 6º, II** (adequação) | 🟢 **Interseção** | Princípio da minimização de dados replicado. Se o tribunal coleta dados além do necessário para o treinamento, viola ambas as normas. | **Minimização**: dupla proteção ao jurisdicionado. |
| 14 | **Art. 27** — integridade, versões, tokens, logs, cópia de datasets | **Art. 46** (segurança) + **Art. 37** (accountability) | 🟡 **Complemento** | A Res. 615 detalha o que a LGPD deixa em aberto: controle de versões, logs auditáveis, retenção mínima de 1 ano. **Instrumento de cobrança**: exigir cópia do dataset utilizado. | Se o tribunal não mantém dataset histórico → viola art. 27, §1º Res. 615 e art. 46 LGPD. |
| 15 | **Art. 28** — isolamento de dados, criptografia, conformidade LGPD na nuvem | **Art. 46** (segurança) + **Art. 33** (transferência internacional se nuvem estrangeira) | 🟢 **Interseção** + 🟡 **Complemento** | A Res. 615 detalha requisitos de isolamento e criptografia. LGPD regula transferência internacional. O Judiciário usando nuvem estrangeira deve garantir conformidade LGPD (cláusulas-padrão, avaliação de impacto). | Risco: tribunal usando API de LLM estrangeira (OpenAI, Anthropic) sem garantir isolamento no Brasil. |
| 16 | **Art. 29** — proteção contra riscos: criptografia, controle de acesso, monitoramento | **Art. 46, §1º** — medidas técnicas e administrativas padrão de segurança | 🟢 **Interseção** | Padrão de segurança replicado. Ambas exigem criptografia, controle de acesso, monitoramento. | A Res. 615 torna a LGPD concretamente exigível no Judiciário. |
| 17 | **Art. 30** — vedação de compartilhamento de dados custodiados com plataformas externas (exceto anonimizados na origem) | **Art. 7º, V** (compartilhamento para política pública) + **Art. 11, II, "a"** + **Art. 48** (incidentes) | 🟠 **Conflito potencial** | LGPD permite compartilhamento mediante base legal ou política pública. Res. 615 veda absolutamente salvo anonimização. **Conflito:** a LGPD autoriza o que a Res. 615 restringe. **Interpretação:** Res. 615 pode ser vista como norma de segurança setorial mais protetiva; válida porque não revoga a LGPD, apenas impõe requisito adicional (anonimização). | **Ponto crítico.** Se o tribunal alega base legal na LGPD para compartilhar dados não anonimizados com API externa, a Res. 615 é um obstáculo adicional. |
| 18 | **Art. 33** — informação ao usuário externo sobre uso de IA, linguagem simples | **Art. 9º** — direito de informação do titular (acesso a dados e finalidade) | 🟢 **Interseção** | Dupla exigência de transparência. O jurisdicionado deve ser informado tanto sobre uso de IA (Res. 615) quanto sobre tratamento de dados pessoais (LGPD). Informações cumulativas. | **Estratégia**: exigir portal único de transparência que atenda a ambas as exigências. |
| 19 | **Art. 42** — comunicação de eventos adversos em 72h | **Art. 48** — comunicação de incidentes de segurança à ANPD + titulares | 🟡 **Complemento** | A Res. 615 fixa prazo mais curto (72h) e foco em "eventos adversos" (mais amplo que "incidente de segurança"). A LGPD exige comunicação à ANPD e aos titulares. **Duas obrigações autônomas.** | O tribunal deve informar à ANPD (LGPD) E ao CNIAJ (Res. 615). Prazos cumulativos. |
| 20 | **Art. 43, §2º** — cooperação técnica com LGPD + normas CNJ | **Art. 50** (boas práticas e governança) | 🟢 **Interseção** | Cooperação técnica deve respeitar LGPD. A Res. 615 adiciona camada de controle setorial. | Cláusula que sujeita parcerias tecnológicas ao duplo crivo. |
| 21 | **Art. 20, II** — uso de dados para treinamento condicionado às bases legais da LGPD | **Art. 7º** (bases legais dados pessoais) + **Art. 11** (bases legais dados sensíveis) | 🟢 **Interseção** | A Res. 615 subordina o uso de dados para treinamento ao regime de bases legais da LGPD. O tribunal DEVE demonstrar qual base legal ampara cada tratamento. | **Gap explorado na entrada #4.** |
| 22 | **Art. 22, §1º** — conformidade LGPD assegurada contratualmente, com monitoramento contínuo | **Art. 46** (segurança) + **Art. 50** (boas práticas) | 🟡 **Complemento** | A Res. 615 exige que a conformidade LGPD de fornecedores seja contratualmente assegurada. A LGPD exige que o controlador (tribunal) verifique o operador. Reforço mútuo. | Cláusula contratual LGPD + Res. 615 é instrumento executável. |
| 23 | **Anexo BR8** — anonimização de documentos para conformidade com normas de privacidade | **Art. 5º, III** (dado anonimizado) + **Art. 12** (anonimização exclui aplicação da LGPD) | 🟢 **Interseção** | A Res. 615 classifica anonimização como baixo risco (BR8). LGPD exclui dado anonimizado de sua incidência (art. 12). Alinhamento. Contudo, anonimização deve ser **irreversível** (art. 5º, III LGPD) — se for reversível, não é anonimização. | **Pitfall:** pseudoanonimização é tratamento de dado pessoal, não anonimização. Exigir comprovação de irreversibilidade. |

---

## 3. Análise de Interseções

### 3.1 Núcleo de Convergência (Interseção Forte)

Os dispositivos a seguir formam um **bloco de proteção conjugada** LGPD × Res. 615:

| Tema | Res. 615 | LGPD | Efeito |
|:-----|:---------|:-----|:-------|
| Revisão humana | Art. 10, I | Art. 20 | Dupla garantia contra automatismo decisório |
| Minimização de dados | Art. 26, §4º | Art. 6º, III | Coleta restrita ao necessário |
| Segurança técnica | Arts. 28-29, 31 | Art. 46 | Medidas de segurança especificadas |
| Privacidade desde concepção | Art. 4º, XIV-XV | Art. 46, §2º | Privacy by design como standard |
| Transparência ao titular | Art. 33 | Arts. 9º e 18 | Informação clara e acessível |
| Accountabilidade | Arts. 12, 14, 22 | Arts. 37, 38, 50 | Governança e documentação |

### 3.2 Oportunidades Jurídicas (Interseção Explorável)

1. **Exigir AIA + RIPD cumulativamente** (entradas #8): Nenhum dos instrumentos substitui o outro. Petição pode requerer ambos.

2. **Exigir base legal LGPD para cada dataset de treinamento** (entrada #4): A Res. 615 é silente quanto à base legal; a LGPD não. Isso cria uma exigência adicional que os tribunais podem estar descumprindo.

3. **Exigir prova de irreversibilidade da anonimização** (entrada #23): Se o tribunal alega anonimização mas é pseudoanonimização (reversível com chave), o dado ainda é pessoal e a LGPD se aplica integralmente.

4. **Dupla comunicação de incidentes** (entrada #19): O tribunal deve comunicar à ANPD (LGPD, art. 48) E ao CNIAJ (Res. 615, art. 42). Prazos e destinatários distintos.

---

## 4. Conflitos Identificados

### 4.1 Conflito Aparente — Uso de Dados para Treinamento (entrada #10)

| Aspecto | Res. 615 (art. 19, §3º, III) | LGPD (arts. 7º e 11) |
|:--------|:------------------------------|:---------------------|
| Regra | Vedação absoluta de uso de dados para treinamento | Permite mediante base legal |
| Rigor | Absoluto | Relativo (depende da base) |
| Natureza | Infralegal setorial | Lei federal |

**Interpretação:** A Res. 615 é mais protetiva. A LGPD é norma geral; a Res. 615 pode impor restrições adicionais desde que não contrarie a LGPD. A vedação **não é contraditória** — é um **plus normativo** setorial. Contudo, se houver base legal específica (ex.: execução de política pública, art. 7º, III LGPD), pode-se argumentar que a Res. 615, como ato infralegal, não pode obstar o que a lei federal permite.

**Risco jurídico para o CNJ:** A vedação absoluta pode ser questionada judicialmente como ultra vires. **Recomendação:** acompanhar eventual ADI ou controle concentrado.

### 4.2 Conflito Aparente — Compartilhamento de Dados (entrada #17)

| Aspecto | Res. 615 (art. 30) | LGPD (arts. 7º, V e 11, II, "a") |
|:--------|:--------------------|:-----------------------------------|
| Regra | Vedado compartilhar dados custodiados, exceto anonimizados na origem | Permite compartilhamento para execução de política pública |
| Natureza | Restrição setorial forte | Permissivo geral com condicionantes |

**Interpretação:** A Res. 615 pode ser vista como **norma de proteção setorial específica**, não como revogação da LGPD. Válida enquanto não contrariar a LGPD (art. 44 preserva a aplicação de outras normas). Contudo, o art. 30 pode conflitar com deveres de cooperação entre órgãos públicos previstos na LGPD.

---

## 5. Complementos (LGPD → Res. 615)

A LGPD fornece à Res. 615 o que a Res. 615 não regula:

| Lacuna da Res. 615 | Suprida pela LGPD | Dispositivo LGPD |
|:--------------------|:------------------|:-----------------|
| Base legal para tratamento | Exige demonstração de base legal | Arts. 7º e 11 |
| Direitos do titular além da informação | Acesso, correção, portabilidade, eliminação | Arts. 9º, 18, 19 |
| Transferência internacional de dados | Controle sobre dados transferidos a servidores estrangeiros | Arts. 33-36 |
| Dados sensíveis (definição) | Categoria autônoma (origem racial, saúde, biometria, etc.) | Art. 5º, II + Art. 11 |
| Consentimento | Requisitos de validade e hipóteses de dispensa | Art. 8º |
| Responsabilidade civil | Regime de responsabilidade do controlador e operador | Arts. 42-45 |
| Sanções administrativas | Multas, suspensão, proibição | Arts. 52-54 |

---

## 6. Lacunas de Proteção (Gap Analysis)

| Situação | Res. 615 regula? | LGPD regula? | Gap | Risco |
|:---------|:----------------:|:------------:|:----|:------|
| Base legal para dados de treinamento | ❌ Não | ✅ Sim | Alto | Tribunais podem tratar dados sem base legal explícita |
| Dados anonimizados reversíveis (pseudoanonimização) | ❌ Não distingue | ✅ Sim (art. 12) | Médio | Tribunal alega anonimização quando é pseudoanonimização |
| Transferência internacional via LLM estrangeira | Parcial (art. 19, §3º, IV) | ✅ Sim (arts. 33-36) | Médio | Uso de ChatGPT/Claude para processo pode configurar transferência irregular |
| Direito de portabilidade de logs de IA | ❌ Não | ✅ Sim (art. 18, V) | Alto | Titular pode requerer portabilidade de dados processados por IA |
| Consentimento do jurisdicionado | ❌ Não | ✅ Sim (art. 8º) | Médio | Jurisdicionado pode não ter sido informado/consentido |
| Responsabilidade civil por danos de IA | Art. 19, §3º, caput (magistrado responsável) | ✅ Sim (arts. 42-45) | Baixo | A Res. 615 atribui responsabilidade ao magistrado, mas não exclui responsabilidade do tribunal como controlador |

---

## 7. Conclusões e Recomendações Estratégicas

### 7.1 Conclusões

1. **A Res. 615 é, em grande parte, uma concretização setorial da LGPD.** Dos 23 cruzamentos analisados, 15 são interseções diretas, 6 são complementos e apenas 2 são conflitos potenciais.

2. **A Res. 615 é mais protetiva que a LGPD em vários aspectos** (vedação absoluta de compartilhamento sem anonimização, vedação de uso para treinamento, prazo mais curto para comunicação de eventos adversos). Isso a torna um **instrumento processual mais forte** para impugnações.

3. **A LGPD cobre lacunas importantes da Res. 615** (bases legais, direitos do titular, transferência internacional, dados sensíveis) — o que significa que a conformidade com a Res. 615 **não exime** o tribunal de cumprir a LGPD.

4. **Dois pontos de conflito normativo** (uso de dados para treinamento e compartilhamento de dados) criam **insegurança jurídica** que pode ser explorada processualmente tanto pela advocacia quanto pelos tribunais.

### 7.2 Recomendações Estratégicas

#### Para Impugnação (Frente 1)

| # | Recomendação | Base |
|:-:|:-------------|:-----|
| A | **Exigir sempre a demonstração da base legal (LGPD)** para cada dataset de treinamento de IA, independentemente da classificação de risco. | LGPD arts. 7º e 11; Res. 615, art. 7º (gap) |
| B | **Exigir AIA (Res. 615) + RIPD (LGPD)** como documentos autônomos e cumulativos, não substitutos. | Res. 615, art. 14; LGPD arts. 38-40 |
| C | **Argüir nulidade** de ato processual quando houver uso de LLM privada com dados sigilosos, com fundamento duplo: Res. 615, art. 19, §3º, IV + LGPD, arts. 11 e 46. | Dupla vedação |
| D | **Exigir comunicação simultânea** de eventos adversos à ANPD (LGPD, art. 48) e ao CNIAJ (Res. 615, art. 42). | Obrigações cumulativas |
| E | **Questionar a pseudoanonimização** de dados de treinamento: se reversível, não é anonimização, e o regime de dados pessoais (LGPD, arts. 7º-11) se aplica integralmente. | LGPD, art. 12; Res. 615, anexo BR8 |

#### Para Governança (Frente 4)

| # | Recomendação | Base |
|:-:|:-------------|:-----|
| F | **Criar programa de governança integrado** que atenda simultaneamente aos requisitos da LGPD (art. 50 — boas práticas) e da Res. 615 (arts. 12-14 — governança). | Dupla exigência |
| G | **Adotar privacy by design documentado** (Res. 615, art. 4º, XIV-XV) como requisito prévio de qualquer aquisição ou desenvolvimento de IA. | Res. 615 + LGPD, art. 46, §2º |
| H | **Inserir cláusula contratual LGPD + Res. 615** em todos os contratos com fornecedores de IA, especialmente LLMs, prevendo vedação de uso de dados para treinamento e anonimização na origem. | Res. 615, art. 20 + art. 43 |
| I | **Realizar mapeamento de dados sensíveis** (LGPD, art. 5º, II) em todos os datasets utilizados para treinamento de IA, com registro da base legal correspondente. | LGPD, art. 11; Res. 615, art. 7º |

#### Para Segurança Adversarial (Frente 2)

| # | Recomendação | Base |
|:-:|:-------------|:-----|
| J | **Implementar política de segurança adversarial** que atenda simultaneamente ao art. 46 LGPD (segurança) e ao art. 2º, XI da Res. 615 (segurança da informação). | Dupla exigência |
| K | **Auditar APIs de LLMs estrangeiras** quanto à conformidade com a LGPD (transferência internacional — arts. 33-36) e com a Res. 615 (vedação de compartilhamento — art. 30). | Conflito potencial monitorado |

#### Para Atuação Preventiva

| # | Recomendação | Base |
|:-:|:-------------|:-----|
| L | **Notificar extrajudicialmente** o tribunal exigindo a apresentação conjunta de AIA (Res. 615) e RIPD (LGPD) antes de ajuizar impugnação. | Instrumento pré-processual |
| M | **Peticionar ao CNIAJ** (Res. 615, arts. 5º, §3º e 9º, §3º) + **notificar ANPD** simultaneamente em caso de violação de dados, provocando dupla supervisão. | Dupla via de fiscalização |

---

## 8. Referências

- **Res. CNJ 615/2025**: `10-19_NORMATIVO/10-res-615-2025.md` (texto integral)
- **Anotação completa**: `10-19_NORMATIVO/12-res-615-anotada.md`
- **Mapa de conexões**: `10-19_NORMATIVO/16-mapa-conexoes.md`
- **LGPD**: Lei 13.709/2018 — disponível em https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm

---

*Documento gerado em 20/jul/2026 para o Repositório Regulamento AI Judiciário.*
