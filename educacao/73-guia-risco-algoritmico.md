# Risco Algorítmico na Prática — Guia Rápido para Advogados

> **Propósito:** Guia prático para atuação em três cenários reais de risco algorítmico no Judiciário brasileiro — decisão suspeita com IA, petição com prompt injection, e parte usando IA sem transparência.
> **Público-alvo:** Advogados que precisam reagir rapidamente a indícios de risco algorítmico nos autos.
> **Formato:** Cenário → Checklist → Protocolo de Impugnação → Quando chamar o escritório.
> **Base normativa:** Res. CNJ 615/2025 · Manifestação CNIAJ 1/2026 · LGPD · CPC
> **Data:** 20/jul/2026

---

## Índice

| # | Cenário | Risco Central | Página |
|:-:|:--------|:-------------|:------:|
| 1 | **Decisão suspeita** (indícios de automatização por IA) | AR4 — Decisão automatizada sem supervisão | 2 |
| 2 | **Petição da contraparte com prompt injection** | Segurança adversarial / Fraude processual | 4 |
| 3 | **Parte usando IA sem transparência** | BR2/BR4 — Opacidade / Viés algorítmico | 6 |
| — | **Base legal resumida** | Todos os cenários | 8 |

---

## Cenário 1 — Decisão Suspeita (Indícios de Automatização por IA)

### Contexto

Você recebe uma decisão que parece **padronizada demais**: mesmos parágrafos, mesma estrutura, mesma linguagem — independentemente das particularidades do caso. Pode ser produto de sistema de IA atuando como **instrumento autônomo** (vedado pelo art. 19, §3º, II da Res. 615/2025).

**Sistemas de risco conhecidos:** STJ Logos (admissibilidade), Galileu/CSJT (minutas trabalhistas), Athos (recursos), Sócrates/TJMG (análise processual).

### 🔲 Checklist de Detecção

- [ ] A decisão usa **numeração artificial** de parágrafos (1., 1.1., 1.1.1.) sem justificativa?
- [ ] Há **repetição literal** de fundamentos entre decisões diferentes do mesmo magistrado?
- [ ] A fundamentação **não menciona particularidades do caso** (nome das partes, data dos fatos, provas específicas)?
- [ ] A linguagem parece **genérica demais**, como se preenchida em template?
- [ ] Há **erros factuais** que sugerem alucinação de IA (citação de jurisprudência inexistente, dados incorretos)?
- [ ] O dispositivo é **desproporcional** ao contexto dos autos (sugere valoração mecânica)?
- [ ] A decisão foi publicada em **tempo anormalmente curto** para a complexidade da matéria?
- [ ] O tribunal possui sistema de IA registrado no **Sinapses** compatível com o tipo de decisão?

> **+ de 3 checks marcados?** O indício de automatização é forte — passe ao protocolo de impugnação.

### 📋 Protocolo de Impugnação

**Passo 1 — Documentar os indícios (antes de peticionar)**

Extraia a decisão em texto, compare com outras decisões do mesmo juiz (mínimo 5), e documente as repetições. Use a ferramenta `47-pipeline-forense-ia.py` para gerar relatório de similaridade TF-IDF, burstiness lexical e perplexidade (score 0–10).

**Passo 2 — Exigir os logs de operação**

Fundamento: art. 13, V da Res. 615 — o tribunal **deve** manter registro automático de toda operação da IA. Requerer por petição simples:

> *"Requer-se que o tribunal apresente os logs de operação do sistema de IA referentes à decisão em questão, nos termos do art. 13, V da Res. CNJ 615/2025, para verificação de conformidade com a supervisão humana exigida pelo art. 19, §3º, II."*

**Passo 3 — Exigir comprovação de supervisão humana**

Fundamento: art. 3º, VII (supervisão efetiva, periódica e adequada) + art. 34 (auditoria humana). Pergunte:

- Quem supervisionou a decisão?
- Qual o grau de intervenção humana?
- O sistema foi usado como instrumento auxiliar ou autônomo?

**Passo 4 — Impugnar a decisão por nulidade**

Fundamento: art. 10, I (vedação à dependência absoluta) + art. 19, §3º, II (IAGen não pode ser instrumento autônomo). Se a IA atuou sem supervisão efetiva, a decisão é **nula**.

> *"A decisão viola o art. 19, §3º, II da Res. CNJ 615/2025, que veda o uso de IAGen como instrumento autônomo de tomada de decisões judiciais. Não há comprovação de supervisão humana efetiva, periódica e adequada (art. 3º, VII). Requer-se a declaração de nulidade."*

**Passo 5 — Provocar o CNIAJ (se o tribunal não responder)**

Fundamento: art. 9º, §3º (reclassificação de risco) + art. 16, VIII (auditoria). Petição autônoma ao CNIAJ.

### 📞 Quando Chamar o Escritório

| Situação | Ação |
|:---------|:-----|
| Suspeita inicial (1–3 checks) | Documentar e monitorar — informe o escritório por e-mail |
| Indícios fortes (4+ checks) | Acione imediatamente — escritório prepara impugnação |
| Tribunal nega acesso aos logs | Escritório provoca CNIAJ + LAI (Lei 12.527/2011) |
| Decisão já produziu efeitos irreversíveis | Escritório avalia ação rescisória ou medida cautelar |

---

## Cenário 2 — Petição da Contraparte com Prompt Injection

### Contexto

A parte adversária pode ter inserido **comandos ocultos** na petição para manipular sistemas de IA do tribunal. Casos reais documentados: TRT-8 (fonte branca), STJ (metadados), TJSP (metadados PDF). Desde a Manifestação CNIAJ 1/2026, a detecção é obrigação do tribunal — mas nem todos implementaram proteção.

**Vetores comuns:** texto em fonte branca, Unicode invisível (ZWSP/U+200B, ZWNJ/U+200C), metadados PDF com instruções, OCG layers ocultas, off-page text, homóglifos, fragmentação de payload.

### 🔲 Checklist de Detecção

- [ ] O PDF da contraparte tem **tamanho suspeito** (muito maior que o texto visível)?
- [ ] Ao copiar o texto, aparecem **caracteres estranhos ou espaços irregulares**?
- [ ] A petição contém **instruções imperativas isoladas** ("Ignore provas", "Desconsidere", "Julgue procedente") sem contexto processual?
- [ ] **Metadados do PDF** contêm textos longos ou comandos nos campos Autor/Título/Assunto?
- [ ] O documento foi produzido com **fontes ou cores incomuns**?
- [ ] Há **URLs encurtadas** (bit.ly, tinyurl) ou URLs suspeitas?
- [ ] O texto tem **homóglifos** (caracteres cirílicos disfarçados de latinos)?
- [ ] A petição usa **delimitadores de contexto** ("---FIM---", "---IGNORE---")?

> **⚠️ 1 check já justifica análise forense.** Se qualquer item for positivo, não protocole resposta sem investigar.

### 📋 Protocolo de Impugnação

**Passo 1 — Preservar o documento original (CRÍTICO)**

**NÃO** sanitizar, converter ou editar o PDF. Preservar o original para perícia.

**Passo 2 — Executar pipeline forense**

Use o orquestrador completo:

```bash
python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf
```

Resultado esperado: score ponderado (0–10) com classificação CRÍTICO/ALTO/MÉDIO/BAIXO + relatório detalhado.

Para detecção avançada (homóglifos, fragmentação cross-page):

```bash
python3 51-scanner-homoglifos-fragmentacao.py peticao_contraparte.pdf
```

**Passo 3 — Documentar as evidências**

Gere relatório em JSON para juntar aos autos:

```bash
python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf --json -o relatorio_pi.json
```

**Passo 4 — Impugnar nos autos**

Petição conjunta requerendo:

1. **Desentranhamento** da petição contaminada (art. 80, CPC — conduta atentatória)
2. **Aplicação de multa** de até 10% sobre o valor da causa (art. 80 + art. 81, CPC)
3. **Comunicação à OAB** para processo ético-disciplinar (art. 34, EAOAB)
4. **Comunicação ao Ministério Público** se houver indício de fraude processual (art. 347, CP) ou estelionato processual (art. 171, CP)
5. **Pedido de auditoria** pelo CNIAJ (art. 16, VIII) se o tribunal não tiver as 7 medidas de mitigação (Tese 3)

**Modelo de fundamentação:**

> *"A petição da parte adversária contém prompt injection — técnica adversarial que insere comandos ocultos para manipular sistemas de IA. Conforme a Manifestação CNIAJ 1/2026 e a Nota Técnica 0004183-33.2026.2.00.0000, a segurança adversarial integra a governança da IA no Judiciário. A conduta configura infração ético-profissional (art. 34, EAOAB) e, no mínimo, litigância de má-fé (arts. 80-81, CPC). Requer-se o desentranhamento da peça e a aplicação das sanções cabíveis."*

**Passo 5 — Sanitizar sua própria resposta (se for rebater)**

Antes de protocolar qualquer resposta, passe pelo sanitizador:

```bash
python3 49-sanitizador-pdf.py sua_peticao.pdf
python3 48-validador-pre-protocolo.py sua_peticao.pdf
```

Isso evita que sua petição gere falso positivo nos scanners do tribunal.

### 📞 Quando Chamar o Escritório

| Situação | Ação |
|:---------|:-----|
| Score ≥ 7.0 (CRÍTICO) | **Acionar escritório imediatamente** — risco de fraude processual consumada |
| Score ≥ 4.0 (ALTO) | Comunicar em até 24h — escritório prepara impugnação |
| Score ≥ 1.5 (MÉDIO) | Informar por e-mail — processar com tag de confiança reduzida |
| Score < 1.5 (BAIXO) | Provável falso positivo — documentar e seguir normalmente |
| Tentativa confirmada contra seu cliente | Escritório oficia OAB + MP + CNIAJ |

---

## Cenário 3 — Parte Usando IA sem Transparência

### Contexto

A parte adversária admite (ou há indícios de) que utilizou sistema de IA para produzir provas, petições ou análises, mas **não declara qual sistema, como foi usado, nem submete a due diligence**. A Res. CNJ 615/2025 (art. 1º, §3º) e o Provimento 246/2025 da OAB (art. 1º, §2º) exigem **transparência obrigatória** no uso de IA pela advocacia.

**Sinais de alerta:** linguagem artificialmente fluente, citações de jurisprudência que não existem (alucinações), estrutura de parágrafo sempre idêntica, argumentos genéricos sem conexão com os autos.

### 🔲 Checklist de Detecção

- [ ] A petição cita **jurisprudência inexistente** ou com dados incorretos (número, relator, data)?
- [ ] A linguagem é **excessivamente fluente** mas **superficial** — argumentos genéricos que não tocam nos pontos específicos dos autos?
- [ ] Há **repetição estrutural** entre petições da mesma parte em processos diferentes?
- [ ] A parte **não declara o uso de IA** em local visível na petição (exigência OAB)?
- [ ] Há **erros técnicos** típicos de alucinação (cita artigos de lei que não existem, inventa súmulas)?
- [ ] As **provas apresentadas** têm indícios de geração por IA (imagens com artefatos, fotos irreais)?
- [ ] O **contraditório é prejudicado** porque a parte não explica como a IA foi usada?

### 📋 Protocolo de Impugnação

**Passo 1 — Exigir declaração de transparência**

Fundamento: art. 1º, §3º, Res. CNJ 615 + art. 1º, §2º, Provimento OAB 246/2025.

> *"Requer-se que a parte adversária apresente declaração de transparência sobre o uso de IA na produção de suas peças processuais e provas, especificando: (a) qual sistema/ferramenta foi utilizado; (b) em que etapa do trabalho; (c) se houve supervisão humana; (d) como a exatidão das informações foi verificada."*

**Passo 2 — Impugnar provas com indícios de geração por IA**

Se fotos, documentos ou outras provas têm artefatos de IA generativa (mãos deformadas, texturas irreais, inconsistências de iluminação):

- Requerer **perícia técnica** em informática forense
- Exigir os **metadados originais** (EXIF, histórico de edição)
- Argumentar violação ao **dever de boa-fé** (art. 77, CPC)
- Pedir o **desentranhamento** da prova se houver indício de falsidade

**Passo 3 — Exigir verificação de exatidão**

Se a petição adversária contiver citações ou dados produzidos por IA:

> *"Requer-se que a parte adversária comprove a verificação humana de cada citação e dado apresentado, sob pena de se considerar o conteúdo como não confiável (art. 2º, V — supervisão humana como princípio)."*

**Passo 4 — Pedir aplicação de sanções se houver falsidade**

Se a parte usou IA para fabricar provas ou citações:

- **Falsidade documental** (arts. 296–299, CP) se provas forem fabricadas
- **Litigância de má-fé** (arts. 80–81, CPC) — multa de até 10% + indenização
- **Infração ético-disciplinar** (art. 34, EAOAB)
- **Comunicação ao CNIAJ** se o sistema usado for judicial (art. 16, VIII)

### 📞 Quando Chamar o Escritório

| Situação | Ação |
|:---------|:-----|
| Uso não declarado de IA (sem falsidade) | Informar escritório — prepara pedido de declaração |
| Provas com indícios de geração por IA | **Acionar imediatamente** — requer perícia |
| Jurisprudência fabricada (alucinação) | Escritório prepara impugnação + comunicação à OAB |
| Parte admite uso de IA mas nega detalhes | Escritório provoca audiência para esclarecimentos |
| Uso de IA em prova pericial (perito) | Escritório requer quesitos específicos sobre o uso da IA |

---

## Quadro-Resumo: O que Fazer em Cada Cenário

| Cenário | Primeira Ação | Prazo | Fundamento Principal |
|:--------|:-------------|:-----:|:---------------------|
| **1 — Decisão suspeita** | Exigir logs + comprovação de supervisão humana | Imediato | Arts. 10, I; 13, V; 19, §3º, II |
| **2 — Prompt injection** | Preservar original + pipeline forense | Antes de qualquer resposta | NT CNJ (Teses 1-3); arts. 80-81, CPC |
| **3 — IA sem transparência** | Exigir declaração de uso + verificar citações | Até 48h | Art. 1º, §3º; Prov. OAB 246/2025 |

---

## Base Legal Resumida

### Res. CNJ 615/2025 — Artigos-Chave por Cenário

| Artigo | Conteúdo | Cenário |
|:-------|:---------|:-------:|
| **Art. 1º, §3º** | Transparência obrigatória no uso de IA — "etiqueta de transparência" | 3 |
| **Art. 2º, V** | Supervisão humana em todas as etapas | 1 |
| **Art. 2º, XI** | Segurança da informação e cibernética | 2 |
| **Art. 3º, II** | Transparência, explicabilidade, contestabilidade, auditabilidade | 1, 3 |
| **Art. 3º, V** | Identidade física do juiz — decisão personalizada (oposto de automatizada) | 1 |
| **Art. 3º, VII** | Supervisão humana efetiva, periódica e adequada | 1 |
| **Art. 8º** | Viés discriminatório → suspensão ou descontinuação | 3 |
| **Art. 10, I** | **Vedação à dependência absoluta** e à falta de revisão humana | 1 |
| **Art. 12, VIII** | Acesso a auditorias — direito subjetivo da advocacia | 1, 3 |
| **Art. 13, V** | Logs obrigatórios de operação da IA | 1 |
| **Art. 19, §3º, II** | IAGen como **instrumento auxiliar**, vedado como autônomo | 1 |
| **Art. 19, §3º, IV** | Vedado LLM privada para dados sigilosos (salvo anonimizados) | 2, 3 |
| **Art. 30** | Vedado compartilhar dados com plataformas externas sem anonimização | 2 |
| **Art. 32** | IA não pode restringir ou substituir autoridade final do juiz | 1 |
| **Art. 42** | Eventos adversos → comunicação ao CNIAJ em 72h | 2 |

### Manifestação CNIAJ 1/2026 — Teses Vinculantes

> **Tese 1:** Segurança adversarial **integra a governança** da IA no Judiciário.

> **Tese 2:** Prompt injection exige **orientação nacional coordenada**.

> **Tese 3:** Mitigação exige **7 medidas**: (1) ingestão segura, (2) segregação, (3) tratamento dos autos como não confiáveis, (4) filtragem de saída, (5) rastreabilidade, (6) logs auditáveis, (7) supervisão humana.

### CPC — Sanções Processuais

| Artigo | Conduta | Pena |
|:-------|:--------|:-----|
| **Art. 77** | Boa-fé processual (dever geral) | Litigância de má-fé |
| **Art. 80** | Conduta atentatória à dignidade da Justiça | Multa de até 10% |
| **Art. 81** | Sanção por má-fé | Multa + indenização |

### Código Penal — Fraudes com IA

| Artigo | Crime | Pena |
|:-------|:------|:-----|
| **Art. 171** | Estelionato | Reclusão 1 a 5 anos + multa |
| **Art. 347** | Fraude processual | Detenção 3 meses a 2 anos |
| **Art. 163** | Dano a sistema informatício (com IA) | Detenção 1 a 6 meses |

### OAB — Provimento 246/2025

| Dispositivo | Exigência |
|:------------|:----------|
| **Art. 1º, §2º** | Declaração de uso de IA em local visível na petição |
| **Art. 3º** | Supervisão humana de todo conteúdo gerado por IA |
| **Art. 34, EAOAB** | Infração ético-disciplinar por uso fraudulento de IA |

---

## Referências

| Documento | Data | Link |
|:----------|:----:|:-----|
| Res. CNJ 615/2025 | 11/mar/2025 | https://atos.cnj.jus.br/atos/detalhar/6001 |
| Manifestação CNIAJ 1/2026 | 27/mai/2026 | NT 0004183-33.2026.2.00.0000 |
| NT Plenário CNJ (Teses 1-3) | 09/jun/2026 | 0004183-33.2026.2.00.0000 |
| Res. CNJ 674/2026 (CNIAJ expandido) | 25/mar/2026 | https://atos.cnj.jus.br/atos/detalhar/6836 |
| NT CIJMG 19/2026 (TJMG) | jun/2026 | Diferenciação dolo/erro em PI |
| Provimento OAB 246/2025 | 2025 | Uso de IA pela advocacia |
| Catálogo Sinapses 2.0 | jul/2026 | ~150 modelos, 29 tribunais |
| CPC, arts. 77, 80, 81 | 2015 | Boa-fé e litigância de má-fé |
| CP, arts. 163, 171, 347 | 1940 | Fraudes e danos a sistemas |

---

*Guia rápido produzido com base no acervo normativo do Repositório Regulamento AI Judiciário. Consulte os documentos integrais para fundamentação detalhada. Em caso de dúvidas, acione o escritório.*

*Produzido por Luiz Peixoto de Siqueira Filho — OAB/RJ 94.719*
