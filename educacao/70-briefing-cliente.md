# Briefing ao Cliente — Riscos Algorítmicos no Judiciário

> **Para:** Clientes do Escritório Luiz Peixoto (OAB/RJ 94.719)
> **Propósito:** Explicar de forma acessível o que são os riscos da Inteligência Artificial (IA) no Judiciário brasileiro, como eles podem afetar o seu processo e o que o escritório faz para proteger você.
> **Inclui:** Roteiro para briefing telefônico (p. 8)
> **Base normativa:** Res. CNJ 615/2025 · Manifestação CNIAJ 1/2026 · Catálogo Sinapses
> **Data:** Julho/2026
> **Classificação:** Uso interno e de clientes

---

## 1. O QUE É IA NO JUDICIÁRIO?

### A "revolução invisível" nos tribunais

O Poder Judiciário brasileiro já usa **Inteligência Artificial (IA)** em larga escala. Hoje existem **cerca de 150 sistemas de IA rodando em 29 tribunais** — do Supremo Tribunal Federal às varas do interior. O nome dessa rede é **Sinapses** (Sistema Nacional de Inteligência Artificial do Poder Judiciário).

Esses sistemas fazem de tudo:

| O que a IA faz | Exemplo concreto |
|:---------------|:-----------------|
| Classificar petições | "Esta petição é um recurso, uma contestação ou uma inicial?" |
| Sugerir minutas de decisão | Redige uma proposta de sentença para o juiz revisar |
| Analisar admissibilidade de recursos | "Este recurso preenche os requisitos para ser julgado?" |
| Pesquisar jurisprudência | Busca casos semelhantes em segundos |
| Detectar padrões em lotes processuais | "Estas 500 ações têm o mesmo pedido de fundo" |

### IA é uma ferramenta, não um juiz

A lei brasileira (Res. CNJ 615/2025) determina que a IA no Judiciário deve ser **apenas uma ferramenta auxiliar**. O juiz humano é quem decide. Mas — e esse é o ponto central deste briefing — **nem sempre isso acontece como deveria**.

---

## 2. OS 4 PRINCIPAIS RISCOS PARA O SEU PROCESSO

### Risco 1 — Decisão automatizada sem supervisão humana (o mais grave)

**O que é:**
O sistema de IA sugere uma decisão, e o juiz apenas "carimba" sem realmente analisar o caso. A máquina virou a juíza de fato.

**Como pode afetar você:**

- Sua causa é decidida por um robô, não por um ser humano
- A decisão ignora as particularidades do seu caso — segue um "modelo padrão"
- Você não tem como contestar uma decisão que não sabe como foi gerada
- Viola o princípio constitucional de que **todo juiz deve analisar pessoalmente cada caso**

**Sinais de alerta:**
- Decisões muito padronizadas, com a mesma estrutura e linguagem para casos diferentes
- Números de seção artificiais (1., 1.1., 1.1.1.)
- Ausência de análise concreta das provas do seu caso específico

**O que a lei diz:**
> A Res. CNJ 615 proíbe expressamente sistemas de IA que "não possibilitem a revisão humana ou que gerem dependência absoluta" (art. 10, I). Se a IA atuou como instrumento autônomo, a decisão pode ser **nula**.

---

### Risco 2 — Viés algorítmico (discriminação pela máquina)

**O que é:**
A IA repete ou amplifica preconceitos humanos nos dados que usou para aprender. Por exemplo: se o histórico de decisões judiciais tem padrões discriminatórios contra determinados grupos, a IA vai aprender e reproduzir esses padrões — só que em escala muito maior.

**Como pode afetar você:**

- Suas provas podem ser desvalorizadas não pelo mérito, mas por um perfil estatístico
- Decisões padronizadas que tratam casos diferentes como se fossem iguais
- Risco de discriminação indireta (invisível, difícil de provar)

**O que a lei diz:**
> A Res. CNJ 615 determina que, se constatado viés discriminatório, o sistema deve ser **suspenso ou eliminado** (art. 8º, §2º). O tribunal tem o dever de publicar uma **Avaliação de Impacto Algorítmico (AIA)** demonstrando que o modelo é justo.

---

### Risco 3 — Prompt injection (comandos ocultos em documentos)

**O que é:**
Uma parte adversária insere **instruções invisíveis** em uma petição — letras brancas sobre fundo branco, caracteres que não aparecem na tela, comandos escondidos nos metadados do PDF — para manipular o sistema de IA que lê o documento.

Pense como se alguém enviasse um documento com **tinta invisível** que só o computador enxerga, dando ordens que o juiz humano nunca viu.

**Casos reais documentados (maio/2026):**

| Tribunal | O que aconteceu | Consequência |
|:---------|:----------------|:-------------|
| **TRT-8 (Parauapebas/PA)** | Duas advogadas inseriram texto em fonte branca para manipular o sistema Galileu | Multa de ~R$ 84 mil + suspensão de 30 dias pela OAB + inquérito por fraude processual |
| **STJ** | Petições com comandos ocultos foram identificadas no sistema Logos | Inquérito policial instaurado |
| **TJSP** | Juiz cível detectou manipulação em petição contra banco | Reportado ao CNJ |

**O que a lei diz:**
> O CNJ reconheceu que **prompt injection é risco real e concreto** (Manifestação CNIAJ 1/2026). Quem insere comandos ocultos comete **fraude processual** (art. 347, CP), **litigância de má-fé** (arts. 80-81, CPC) e **infração ético-disciplinar** (Estatuto da OAB, art. 34).

---

### Risco 4 — Opacidade (caixa-preta)

**O que é:**
O sistema de IA é uma "caixa-preta": entra o seu caso, sai uma resposta, mas ninguém — nem o advogado, nem o juiz, nem o tribunal — consegue explicar **como** a resposta foi gerada.

**Como pode afetar você:**

- Seu advogado não consegue contestar adequadamente porque não sabe como a conclusão foi formada
- O direito ao contraditório (de se defender) fica esvaziado
- A decisão judicial perde sua obrigação constitucional de ser motivada (art. 93, IX, CF)

**O que a lei diz:**
> Transparência, explicabilidade, contestabilidade e auditabilidade são **princípios obrigatórios** (Res. 615, art. 3º, II). O tribunal deve fornecer relatórios de transparência, manuais do sistema e acesso aos logs de operação.

---

## 3. O QUE O ESCRITÓRIO FAZ PARA DETECTAR E IMPUGNAR

### 🛡️ Proteção antes de protocolar (nossas petições)

Toda petição que sai do escritório passa por **dois filtros de segurança obrigatórios**:

| Filtro | O que faz |
|:-------|:----------|
| **Sanitizador de PDF** | Remove metadados suspeitos, caracteres Unicode invisíveis, JavaScript oculto, layers de objetos OCG |
| **Validador Pré-Protocolo** | Executa 5 scanners diferentes, aplica whitelist de linguagem jurídica legítima e gera uma **Certidão Negativa** |

**Workflow padrão:**
```
Petição pronta → Sanitizar → Validar → Certidão → Protocolar
```

A **Certidão Negativa** comprova que o documento está limpo e demonstra boa-fé processual (art. 77, CPC).

### 🔍 Detecção de riscos em documentos recebidos

Quando recebemos documentos da contraparte ou decisões judiciais suspeitas, executamos uma **pipeline forense completa** que analisa:

- ✅ Decisões padronizadas (indício de automatização sem supervisão)
- ✅ Caracteres Unicode invisíveis (indício de prompt injection)
- ✅ Metadados PDF com instruções incomuns
- ✅ Padrões de linguagem que sugerem viés algorítmico
- ✅ Indícios de uso de IA na redação da decisão

### ⚖️ Impugnação

Se identificamos risco concreto, adotamos as medidas cabíveis conforme o caso:

| Risco detectado | O que fazemos |
|:----------------|:--------------|
| Decisão automatizada sem supervisão | Impugnação com pedido de nulidade (art. 10, I c/c art. 19, §3º, II, Res. 615) |
| Prompt injection pela contraparte | Impugnação nos autos + comunicação à OAB + notificação ao CNIAJ |
| Viés algorítmico | Pedido de suspensão do sistema + exigência da Avaliação de Impacto Algorítmico |
| Opacidade | Exigência de relatórios de transparência e logs de operação (art. 13, V) |

### 🏛️ Transparência ativa

Cada petição do escritório inclui uma **marcação explícita de transparência**:

> *"Esta petição foi submetida ao Validador Pré-Protocolo e certificada como livre de prompt injection. Nenhum caractere Unicode invisível, metadado adversarial, texto oculto ou instrução de sistema está presente neste documento."*

---

## 4. ROTEIRO PARA BRIEFING TELEFÔNICO

> *Instruções para Luiz Peixoto ao ligar para o cliente.*

**Duração estimada:** 5 a 8 minutos.
**Tom:** Calmo, confiante, acessível. Nada de juridiquês.

---

### Abertura (30 segundos)

> *"Sr./Sra. [Cliente], estou ligando para falar sobre um assunto novo e importante que está acontecendo nos tribunais. O Judiciário está usando Inteligência Artificial para ajudar a analisar processos — e isso traz riscos que precisamos conhecer. Vou explicar em 5 minutos o que está acontecendo e o que o escritório está fazendo para te proteger. Pode ser agora?"*

---

### Bloco 1 — O que está mudando (1 minuto)

> *"Hoje, quase todos os tribunais do Brasil — são 29 — usam sistemas de IA para ler petições, pesquisar jurisprudência e até sugerir decisões para os juízes. Isso se chama Sinapses. É uma ferramenta, mas tem riscos.*

> *O principal risco é o seguinte: às vezes o juiz confia tanto no sistema que acaba não analisando o caso pessoalmente como deveria. A máquina sugere, e o juiz apenas concorda. Seu processo pode acabar sendo decidido mais pelo robô do que pelo ser humano."*

---

### Bloco 2 — Os riscos específicos (2 minutos)

> *"Tem quatro riscos principais que a gente monitora:*

> *1º — **Decisão de robô:** A IA sugere uma decisão padrão e o juiz carimba. Suas provas específicas não são analisadas.*

> *2º — **Preconceito da máquina:** Se os dados que a IA aprendeu têm preconceito — contra sua classe social, sua região, seu tipo de caso — ela repete esse preconceito, só que em escala muito maior.*

> *3º — **Comandos ocultos:** Já aconteceu de uma parte escrever instruções invisíveis no documento — letra branca sobre branco — para enganar o sistema. O juiz não vê, mas a IA lê e obedece. Isso já deu multa de 84 mil reais e suspensão de advogados.*

> *4º — **Caixa-preta:** Muitos sistemas não explicam como chegaram à resposta. Seu advogado não consegue contestar adequadamente porque não sabe o que aconteceu por dentro.*

> *Esses riscos são **reais**. Em maio de 2026, o CNJ — o órgão que controla o Judiciário — reconheceu oficialmente que eles existem e determinou providências."*

---

### Bloco 3 — O que o escritório faz (1 minuto e meio)

> *"A boa notícia: o escritório já está preparado. A gente tem três camadas de proteção:*

> *1️⃣ **Antes de protocolar:** Toda petição que a gente envia passa por um filtro de segurança. A gente sanitiza o PDF, remove qualquer coisa suspeita e emite um certificado de que o documento está limpo. Isso protege você de acusações e garante boa-fé.*

> *2️⃣ **Documentos recebidos:** Se a outra parte enviar algo suspeito, a gente tem ferramentas para detectar — comandos ocultos, decisões padronizadas, indícios de viés.*

> *3️⃣ **Impugnação:** Se a gente encontra algo, agimos rápido. Dependendo do caso, a gente pode pedir a nulidade da decisão, comunicar a OAB, ou exigir que o tribunal explique como o sistema funcionou.*

> *Em resumo: **você não está desprotegido**. O escritório já tem as ferramentas e os protocolos."*

---

### Bloco 4 — O que o cliente deve fazer (30 segundos)

> *"Da sua parte, só peço três coisas:*

> *1. Se receber qualquer documento estranho, **não mexa nele** — me encaminhe o original do jeito que veio.*
> *2. Se vir uma decisão que parece copiada, genérica, que não fala do seu caso específico, **me avise**.*
> *3. Confie no processo — a gente está monitorando isso de perto."*

---

### Encerramento (30 segundos)

> *"Vou te enviar um resumo por escrito também. Qualquer dúvida, pode me ligar ou mandar WhatsApp. Estou à disposição. Combinado?"*

---

## 5. PERGUNTAS FREQUENTES

### "Meu processo está em risco?"

**Não necessariamente.** Os riscos existem, mas o escritório tem protocolos para detectá-los e agir. A maioria dos processos segue normalmente. O briefing serve para você saber o que observar.

### "O que eu faço se receber uma decisão que parece 'padrão'?"

Me encaminhe o original. Nossa pipeline forense analisa se há indícios de automatização sem supervisão humana. Se houver, impugnamos.

### "Isso é coisa de tribunal grande ou pode acontecer no meu processo?"

Pode acontecer em **qualquer tribunal** que use sistemas de IA. Hoje são 29 tribunais com cerca de 150 modelos diferentes — incluindo varas estaduais, federais e trabalhistas.

### "O tribunal não me protege contra isso?"

**Depende do tribunal.** Alguns sistemas já têm proteções (Galileu na Justiça do Trabalho, STJ Logos). Outros ainda estão implementando. **Por isso o escritório tem sua própria camada de proteção** — não dependemos exclusivamente do tribunal.

### "Preciso fazer alguma coisa do meu lado?"

Apenas:
- Enviar documentos ao escritório **em formato PDF original** (não escaneado de impressão)
- Não inserir comentários ou anotações nos arquivos
- Em caso de documentos recebidos da outra parte, **encaminhar o original** sem modificações
- Ficar atento a decisões que pareçam "genéricas demais"

### "Isso aumenta o custo do meu processo?"

**Não.** As medidas de segurança fazem parte dos procedimentos internos do escritório e **não geram custos adicionais**. Pelo contrário: protegem você contra riscos que poderiam resultar em nulidades, multas ou prejuízos processuais.

---

## REFERÊNCIAS

- **Res. CNJ 615/2025** — Regulamenta o uso de IA no Poder Judiciário (arts. 2º, 3º, 8º, 10, 13, 19, 28-30, 32)
- **Manifestação Técnica CNIAJ 1/2026** — Primeiro instrumento nacional de segurança adversarial
- **Nota Técnica 0004183-33.2026.2.00.0000** — Aprovada pelo Plenário do CNJ em 09/jun/2026
- **Catálogo Sinapses** — ~150 modelos de IA em 29 tribunais
- **CPC, arts. 77, 80, 81** — Dever de boa-fé e sanções por litigância de má-fé
- **CP, art. 347** — Fraude processual
- **CF, art. 93, IX** — Dever de motivação das decisões judiciais

---

> *Este briefing é atualizado periodicamente conforme a evolução normativa e jurisprudencial. Em caso de dúvidas, consulte o escritório.*
>
> **Luiz Peixoto de Siqueira Filho — OAB/RJ 94.719**
> *Contato: (whatsapp/telefone do escritório)*
