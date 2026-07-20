# Checklist: Minha Decisão foi Automatizada?

> **Ferramenta de Diagnóstico para Advogados** — 19 perguntas para avaliar se uma decisão judicial foi influenciada por IA, com base na Res. CNJ 615/2025, Manifestação CNIAJ 1/2026 e técnicas de análise forense textual.
>
> *Formato de uso: para cada pergunta, responda SIM ou NÃO. Some os pesos dos SIMs ao final.*

---

## Instruções de Uso

1. **Tenha a decisão em mãos** (PDF ou texto integral).
2. **Leia cada pergunta** e assinale SIM ou NÃO com base no texto da decisão.
3. **Cada pergunta tem um peso** (1 a 3) conforme sua relevância diagnóstica.
4. **Some os pesos** de todas as respostas SIM.
5. **Consulte a seção "Interpretação do Escore"** para orientação sobre os próximos passos.

> ⏱️ **Tempo estimado:** 15 a 20 minutos.

---

## Bloco 1 — Sinais Linguísticos

| # | Pergunta (SIM/NÃO) | Explicação | Peso | Indicador |
|:-:|:-------------------|:-----------|:----:|:---------:|
| 1 | **A decisão usa conectivos formulaicos em excesso?** | Palavras como *destarte, outrossim, com efeito, data venia, não obstante, ante o exposto, nesse sentido* aparecem com frequência (>5 ocorrências). Esses conectivos são marcas registradas de textos gerados por IAGen, que recorre a eles como muletas de coesão textual. | 2 | Linguagem padronizada |
| 2 | **Os parágrafos têm comprimento artificialmente uniforme?** | Conte quantas palavras tem cada parágrafo. Se a variação entre eles é muito pequena (todos com ~30–40 palavras, por exemplo), isso sugere geração automatizada. Textos humanos naturalmente alternam parágrafos longos (fundamentação) e curtos (conclusões). O **coeficiente de variação (CV)** abaixo de 0,4 é indicador técnico de suspeita. | 2 | Estrutura rígida |
| 3 | **A decisão repete as mesmas frases ou estruturas ao longo do texto?** | Expressões como *"Registre-se que"*, *"Importa destacar"*, *"Ressalte-se"* aparecem múltiplas vezes no mesmo documento, ou frases inteiras se repetem em parágrafos diferentes. IAGen tende a reutilizar templates frasais dentro do mesmo texto. | 1 | Repetição de padrões textuais |
| 4 | **A linguagem é genérica, sem adaptação ao caso concreto?** | A decisão poderia ser aplicada a qualquer processo similar com a simples troca de nomes e valores? Se sim, é sinal de texto gerado por IA sem curadoria humana. Decisões humanas mencionam particularidades do caso, dados específicos das partes, nuances da prova. | 3 | Ausência de fundamentação individualizada |
| 5 | **A riqueza vocabular é baixa?** | O texto usa sempre as mesmas palavras para se referir aos mesmos conceitos (ex.: sempre "autor", nunca variando com "requerente", "demandante", "parte autora"). A **riqueza lexical** (razão entre palavras únicas e total de palavras) abaixo de 0,25 é indicador técnico de geração automatizada. | 1 | Linguagem padronizada |
| 6 | **A variação de comprimento entre frases é anormalmente baixa (burstiness frasal reduzido)?** | Textos humanos naturalmente alternam frases curtas (conclusões, transições) e longas (fundamentação analítica). IAGen produz frases de comprimento artificialmente uniforme. O pipeline forense mede o **burstiness frasal** — valores abaixo de 0,3 indicam baixa variabilidade, característica de geração automatizada. Compare a menor e a maior frase da decisão: a diferença é pequena? | 2 | Burstiness anormal |

---

## Bloco 2 — Indicadores Processuais

| # | Pergunta (SIM/NÃO) | Explicação | Peso | Indicador |
|:-:|:-------------------|:-----------|:----:|:---------:|
| 7 | **A decisão deixa de enfrentar argumentos específicos das partes?** | Viola o art. 489, §1º, IV do CPC. Se a petição levantou 5 argumentos e a decisão só responde a 2 de forma genérica, há indício de que o texto foi gerado por IA que não processou integralmente os autos. A ausência de enfrentamento particularizado é o indicador mais forte de automatização. | 3 | Ausência de fundamentação individualizada |
| 8 | **Cita "jurisprudência pacífica" ou "entendimento consolidado" sem identificar o julgado?** | Expressões como *"A jurisprudência pacífica do STJ é no sentido..."* sem número do processo, relator ou data são marca registrada de IAGen. IAGen "inventa" a existência de jurisprudência consolidada quando não consegue recuperar um precedente real. A Res. CNJ 615/2025, art. 2º, IX exige fontes rastreáveis. | 2 | Repetição de padrões textuais |
| 9 | **Os precedentes citados não têm relação analógica com o caso?** | A decisão menciona súmulas ou precedentes, mas não explica por que se aplicam ao caso concreto. IAGen frequentemente "cola" precedentes sem fazer a subsunção, criando uma fundamentação aparente mas vazia. | 2 | Ausência de fundamentação individualizada |
| 10 | **Não há menção ao uso de IA na decisão, mas há indícios de automatização?** | A Res. CNJ 615/2025, art. 19, §6º faculta ao magistrado mencionar o uso de IA, mas o art. 21, §2º exige registro interno. Se a decisão tem múltiplos sinais de IA (respostas SIM neste checklist) e **não** menciona uso de IA, isso não é prova, mas fortalece a suspeita. | 1 | Linguagem padronizada |
| 11 | **A decisão não pondera teses conflitantes?** | Em casos com provas divididas ou teses jurídicas opostas, a decisão simplesmente acolhe uma versão sem enfrentar a contradição. Humanos tendem a reconhecer a complexidade ("Não obstante os argumentos do réu..."); IAGen opta pela via linear. | 2 | Ausência de fundamentação individualizada |

---

## Bloco 3 — Indicadores Estruturais

| # | Pergunta (SIM/NÃO) | Explicação | Peso | Indicador |
|:-:|:-------------------|:-----------|:----:|:---------:|
| 12 | **A decisão usa numeração artificial de seções e parágrafos?** | Esquemas como *"1. RELATÓRIO / 1.1. / 1.1.1. / 2. FUNDAMENTAÇÃO / 2.1. / 2.1.1."* são característicos de IAGen. Humanos organizam o texto por conteúdo, não por numeração hierárquica artificial. O pipeline forense (47-pipeline-forense-ia.py) usa este indicador no classificador heurístico. | 1 | Estrutura rígida |
| 13 | **A estrutura do texto é invariável entre seções?** | Todas as seções seguem o mesmo padrão: mesmo número de parágrafos, mesma extensão, mesma quantidade de citações. Decisões humanas têm assimetria natural entre relatório (descritivo), fundamentação (analítica, mais longa) e dispositivo (sucinto). | 2 | Estrutura rígida |
| 14 | **O parágrafo de fundamentação tem extensão muito similar ao de relatório?** | Meça o número de linhas do relatório e da fundamentação. Em decisões humanas, a fundamentação costuma ser 2× a 3× maior que o relatório. Se são proporcionais, há suspeita de preenchimento automatizado. | 1 | Estrutura rígida |
| 15 | **É possível identificar um "template" visível na diagramação?** | Cabeçalhos, rodapés, espaçamentos ou marcações que parecem vir de um modelo pré-formatado, sem adaptação ao caso. IAGen frequentemente gera estruturas com padding visual uniforme. | 1 | Repetição de padrões textuais |

---

## Bloco 4 — Análise de Padrão Decisório

| # | Pergunta (SIM/NÃO) | Explicação | Peso | Indicador |
|:-:|:-------------------|:-----------|:----:|:---------:|
| 16 | **Outras decisões do mesmo juiz, na mesma data, têm estrutura idêntica?** | Esta é a **pergunta mais importante do checklist**. Acesse o DJE da mesma data e compare 3 a 5 decisões do mesmo magistrado. Se todas seguem o mesmo template textual (parágrafos no mesmo lugar, mesmas expressões, mesma estrutura de numeração), o uso de IAGen é altamente provável. O pipeline forense detecta isso via similaridade TF-IDF (limiar >0,85). | 3 | Repetição de padrões textuais |
| 17 | **A decisão foi publicada com velocidade incomum?** | Se o processo teve conclusão ao juiz e a decisão foi publicada em horas ou no dia seguinte, em casos complexos (mais de 100 laudas, múltiplas partes, provas periciais), há indício de automação. Compare com o tempo médio de outros despachos do mesmo juízo. | 1 | Estrutura rígida |
| 18 | **A decisão contém a frase "toda a produção da IA foi conferida por ação humana" ou similar?** | Esta frase tornou-se conhecida após caso no TJDFT (2025) em que o tribunal considerou que a simples declaração não substitui a supervisão humana efetiva. É um **contraindicador** — se presente, o tribunal reconhece o uso de IA e tenta justificar supervisão. Exija comprovação documental da supervisão. | 2 | Linguagem padronizada |
| 19 | **Diferentes juízes (mesma vara ou câmara) produzem decisões com estrutura textual idêntica?** | Se o mesmo padrão de redação aparece em decisões de magistrados diferentes, é altamente provável que todos utilizem o mesmo sistema de IA generativa (ex.: Sinapses, Galileu, sistema local). Isso pode indicar dependência institucional de IAGen sem individualização. | 2 | Repetição de padrões textuais |

---

## Interpretação do Escore

Some os pesos de todas as respostas SIM.

| Escore | Classificação | Conduta Recomendada |
|:------:|:-------------|:-------------------|
| **0–4** | 🟢 **Baixa suspeita** | A decisão provavelmente é de redação humana. Acompanhe o caso normalmente. |
| **5–9** | 🟡 **Suspeita moderada** | Reúna evidências adicionais antes de recorrer. Colete outras decisões do mesmo juiz (DJE da mesma data) e execute o pipeline forense (`47-pipeline-forense-ia.py`). Considere requerer informações sobre uso de IA com base no art. 33 da Res. CNJ 615/2025. |
| **10–14** | 🟠 **Suspeita elevada** | Há indícios consistentes de automatização. Recomenda-se: (a) impugnação epistemológica com pedido de nulidade (art. 10, I c/c art. 19, §3º, II da Res. 615/2025); (b) requerer acesso aos logs de operação (art. 13, V e art. 12, VIII); (c) peticionar ao CNIAJ requerendo auditoria (art. 5º, §3º). |
| **15+** | 🔴 **Suspeita muito elevada** | Múltiplos indicadores convergentes. A probabilidade de decisão automatizada sem supervisão humana efetiva é alta. Ação imediata: (a) interpor recurso com preliminar de nulidade; (b) requerer instauração de incidente de verificação de autenticidade (art. 436, CPC); (c) representar ao CNIAJ e à Corregedoria. |

---

## O que Fazer se SIM para Múltiplas Perguntas

### Passo 1 — Documentar as Evidências (antes de recorrer)

1. **Baixe a decisão** em PDF e salve com nome padronizado (`decisao_[processo]_[data].pdf`).
2. **Fotografe ou screenshote** inconsistências específicas (numeração artificial, frases repetidas).
3. **Colete 3 a 5 decisões do mesmo juiz** no DJE da mesma semana.
4. **Execute o pipeline forense** (`47-pipeline-forense-ia.py`) nos textos coletados:
   ```bash
   python3 47-pipeline-forense-ia.py
   # O script gera relatório com score (0-10), nível de suspeição e evidências.
   ```
5. **Compare as similaridades**: se a similaridade TF-IDF entre decisões for >0,85, há forte indício de template compartilhado.

### Passo 2 — Fundamentar o Pedido

Na petição, articule:

| Base Legal | Argumento |
|:-----------|:----------|
| Res. CNJ 615, art. 2º, V | Supervisão humana obrigatória em todas as etapas |
| Res. CNJ 615, art. 3º, II | Transparência, explicabilidade, contestabilidade, auditabilidade |
| Res. CNJ 615, art. 3º, V | Devido processo, identidade física do juiz — decisão deve ser personalizada |
| Res. CNJ 615, art. 3º, VII | Supervisão humana efetiva, periódica e adequada |
| Res. CNJ 615, art. 10, I | Vedação a solução que não possibilite revisão humana |
| Res. CNJ 615, art. 19, §3º, II | IAGen vedada como instrumento autônomo de decisão |
| Res. CNJ 615, art. 33 | Direito do advogado de ser informado sobre uso de IA |
| CPC, art. 489, §1º | Fundamentação: enfrentamento de todos os argumentos |
| CPC, art. 436 | Incidente de verificação de autenticidade |

### Passo 3 — Requerer Provas

Formule requerimentos específicos:

1. **Logs de operação do sistema de IA** (art. 13, V c/c art. 12, VIII da Res. 615/2025).
2. **Relatório de transparência** do tribunal (art. 12, I).
3. **Avaliação de Impacto Algorítmico (AIA)** se o sistema for de alto risco (art. 14).
4. **Registro Sinapses** do sistema utilizado (art. 24).
5. **Certidão** informando se houve uso de IA na elaboração da decisão (art. 33 c/c art. 19, §6º).

### Passo 4 — Peticionar ao CNIAJ

Se houver resistência do juízo, provoque o CNIAJ:

> **Fundamento:** Res. CNJ 615/2025, art. 5º, §3º (direito de peticionar) + art. 9º, §3º (reclassificação de risco) + art. 16, VIII (determinação de auditoria).
>
> **Objeto:** Requerer auditoria do sistema de IA utilizado pelo juízo e acesso aos relatórios de conformidade.

### Passo 5 — Prazo e Estratégia

| Situação | Ação | Prazo |
|:---------|:-----|:------|
| Decisão interlocutória | Agravo de instrumento | 15 dias úteis |
| Sentença | Apelação com preliminar de nulidade | 15 dias |
| Decisão monocrática (Tribunal) | Agravo interno | 15 dias |
| Qualquer decisão | Petição autônoma ao CNIAJ | Sem prazo específico |

---

## Limitações do Checklist

1. **Falso positivo:** Decisões de juízes muito experientes podem ser concisas e padronizadas sem uso de IA — o checklist é um **indicador**, não uma prova.
2. **Falso negativo:** IAGen bem ajustada (com fine-tuning em decisões reais) pode produzir textos difíceis de distinguir de humanos.
3. **Complementaridade:** Este checklist deve ser usado em conjunto com o pipeline forense computacional (`47-pipeline-forense-ia.py`) e detectores externos (GPTZero, IsGen, ZeroGPT) quando disponíveis.
4. **Art. 19, §6º:** A ausência de menção ao uso de IA na decisão **não é**, isoladamente, ilegal. A ilegalidade está na ausência de supervisão humana efetiva (art. 2º, V e art. 3º, VII) ou no uso como instrumento autônomo (art. 19, §3º, II).

---

## Fundamentação Técnica

| Indicador | Métrica Técnica (Pipeline Forense) | Ref. |
|:----------|:-----------------------------------|:-----|
| Uniformidade de parágrafos | CV parágrafo < 0,4 | `47-pipeline-forense-ia.py` — classificador heurístico |
| Conectivos formulaicos | Frequência > 5 ocorrências | `47-pipeline-forense-ia.py` — lista `CONECTIVOS_SUSPEITOS` |
| Baixa burstiness | Burstiness lexical < 0,3 | `47-pipeline-forense-ia.py` — `analisar_burstiness()` |
| Alta similaridade entre decisões | Similaridade TF-IDF > 0,85 | `47-pipeline-forense-ia.py` — `analisar_similaridade()` |
| Baixa riqueza lexical | Riqueza lexical < 0,25 | `47-pipeline-forense-ia.py` — `extrair_caracteristicas()` |
| Jurisprudência genérica | > 3 menções sem numeração de processo | `47-pipeline-forense-ia.py` — `jurisprudencia_generica` |
| Numeração artificial | `uso_numeracao = True` | `47-pipeline-forense-ia.py` — regex de numeração |

---

## Referências Normativas

- **Res. CNJ 615/2025** — Diretrizes para uso de IA no Judiciário (arts. 2º, V; 3º, II, V, VII; 10, I; 19, §3º, II; 19, §6º; 21; 33)
- **Manifestação CNIAJ 1/2026** — Segurança adversarial no Judiciário (Teses 1, 2, 3)
- **CPC, arts. 489, §1º e 436** — Fundamentação e verificação de autenticidade
- **Pipeline Forense:** `47-pipeline-forense-ia.py` — Análise TF-IDF, burstiness, classificador heurístico
- **Protocolo de Impugnação:** `51-protocolo-impugnacao.md` — Roteiro recursal
- **Template de Transparência:** `53-marcacao-explicita.md` — Boas práticas de documentação

---

> **Versão:** 1.0 — Julho/2026
> **Autor:** Luiz Peixoto (OAB/RJ 94.719)
> **Licença:** Uso livre para advogados — cite a fonte.
