# Minuta de Contestação por Má-Fé — Refutação de Acusação de Prompt Injection

> **Propósito:** Refutar acusação infundada de prompt injection formulada pela parte contrária, com base na ausência de prova técnica, no ônus probatório do acusador, na demonstração de due diligence mediante sanitização e validação pré-protocolo, e na responsabilidade do sistema (CNIAJ Tese 3) por falhas de detecção.
> **Data:** 20/07/2026
> **Base normativa:** Res. CNJ 615/2025, arts. 2º, XI e 19, §3º; Manifestação CNIAJ 1/2026 (Teses 1, 2 e 3); Nota Técnica CNJ 0004183-33.2026.2.00.0000; CPC, arts. 77, 80, 81, 350 e 351; CP, art. 347.
> **GATE 2.5:** (1) fonte documental ✓ (2) falseabilidade ✓ (3) framing ato→consequência ✓ (4) sem linguagem decisória ✓ (5) endereçamento 1ª linha ✓ (6) réplica arts.350-351 ✓ (7) sem precedentes não verificados ✓
> **Skill associada:** `56-contestacao-ma-fe`

---

## Endereçamento

EXCELENTÍSSIMO(A) SENHOR(A) DOUTOR(A) JUÍZ(A) DE DIREITO DA ___ VARA ___ DA COMARCA DE ___

Processo nº _________-__.___.____._.___.____

---

## Qualificação e Tempestividade

**[NOME DA PARTE],** por seu advogado que esta subscreve, nos autos da **Ação _____** que lhe move **[NOME DA PARTE CONTRÁRIA],** processo em epígrafe, vem, respeitosamente, à presença de Vossa Excelência, com fundamento nos arts. 350 e 351 do Código de Processo Civil, apresentar

## CONTESTAÇÃO À ALEGAÇÃO DE MÁ-FÉ

em face da irrogada acusação de prática de **prompt injection**, formulada incidentalmente pela parte autora em sua petição de ID _____, pelos fatos e fundamentos a seguir expostos.

---

## I — DA AUSÊNCIA DE PROVA TÉCNICA — ÔNUS DO ACUSADOR

### 1.1. Alegação genérica desacompanhada de prova

A parte contrária alegou que o documento apresentado por este patrono conteria **comandos ocultos de prompt injection**, supostamente inseridos para manipular eventual sistema de inteligência artificial utilizado por este Juízo.

A imputação é **gravíssima**. A acusação de litigância de má-fé com emprego de fraude processual (art. 80, III e V, CPC c/c art. 347 do CP) importa em juízo de reprovação que — se acolhido — pode levar a multa de até 10% sobre o valor da causa, indenização (art. 81, CPC), comunicação ao Ministério Público e à OAB, e, no limite, responsabilização criminal.

Contudo, **a acusação não veio acompanhada de nenhum elemento técnico mínimo** que a sustente. Não há:

- Laudo pericial (nem preliminar);
- Relatório de scanner de prompt injection;
- Captura de tela evidenciando caracteres Unicode invisíveis;
- Análise de metadados do PDF;
- Identificação de texto oculto (white-on-white, off-page, OCG layers);
- Nada além da simples **afirmação** de que o documento conteria injeção.

### 1.2. O ônus da prova de prompt injection é de quem alega

A Nota Técnica aprovada pelo Plenário do CNJ (Processo nº 0004183-33.2026.2.00.0000, Rel. Cons. Rodrigo Badaró, 09/jun/2026) e a Manifestação Técnica CNIAJ nº 1/2026 estabelecem distinção fundamental entre:

| Natureza | Alucinação de IA (erro) | Prompt Injection (dolo) |
|:---------|:-----------------------:|:----------------------:|
| Intenção | Negligente | Dolosa |
| Carga probatória | Do usuário do sistema | **Do acusador** |
| Sanção | Correção + advertência | Multa + suspensão + possível crime |

(Nota Técnica CIJMG 19/2026, confirmada pelo Plenário do CNJ em 09/jun/2026)

A **Tese 1** da Manifestação CNIAJ 1/2026 estabelece que a **segurança adversarial integra a governança do sistema de IA**, não sendo responsabilidade do usuário ou da parte processual:

> *"A segurança adversarial de sistemas de inteligência artificial integra a governança da IA no Poder Judiciário e constitui componente necessário da segurança da informação e da confiança pública na prestação jurisdicional."*

Desse modo, o ônus de detectar, documentar e provar a existência de prompt injection é **do sistema de IA e do tribunal que o opera** — não da parte que apresenta sua petição. Se o tribunal não possui mecanismos de detecção (scanners), ou se os possui e nada detectaram, a alegação é insustentável.

### 1.3. CNIAJ Tese 3 — Prompt injection como due diligence violada pelo acusador

A **Tese 3** da Manifestação CNIAJ 1/2026 estabelece que o prompt injection constitui **violação do dever de due diligence**. Contudo, o dever de due diligence recai primariamente sobre **quem opera o sistema de IA**, não sobre a parte que apresenta peça processual:

> A mitigação de vulnerabilidades de prompt injection demanda, no mínimo: (1) ingestão segura de documentos; (2) segregação de conteúdo suspeito; (3) tratamento dos autos como fonte não confiável; (4) filtragem de saída; (5) rastreabilidade; (6) logs auditáveis; (7) supervisão humana significativa.

A parte contrária, ao formular acusação de prompt injection **sem demonstrar a observância de qualquer das 7 medidas**, revela que a falha de due diligence é exclusivamente **sua** — ou, mais precisamente, do sistema de IA que utiliza e das salvaguardas que deveria ter implementado e não implementou (ou implementou deficientemente).

Nos termos da **Tese 3**, se o sistema de IA não possui mecanismos de detecção robustos (ingestão segura, segregação de conteúdo suspeito, filtragem de saída, supervisão humana), então **qualquer alegação de prompt injection carece de lastro técnico mínimo**, pois não é possível distinguir entre:

- (a) um ataque adversarial real;
- (b) um falso positivo motivado por linguagem jurídica legítima;
- (c) uma alucinação do próprio sistema de detecção.

### 1.4. Aplicação do art. 350 do CPC

Nos termos do art. 350 do CPC:

> *"Se o réu contestar a alegação do autor, especificando os fatos que a ela se contrapõem, o juiz designará audiência de instrução e julgamento, quando houver prova testemunhal a produzir ou quando a parte o requerer."*

A parte contrária acusou, mas **não especificou**:
- Em que local do documento estariam os comandos ocultos;
- Qual técnica de injeção teria sido utilizada;
- Qual scanner teria detectado a suposta injeção;
- Quais caracteres Unicode, metadados ou elementos estruturais constituiriam a injeção.

A contestação é específica: **o documento foi submetido a validação técnica e certificado como livre de prompt injection**, conforme demonstrado no tópico seguinte.

---

## II — DA DUE DILIGENCE — DOCUMENTO SANITIZADO E VALIDADO

### 2.1. Sanitização prévia (art. 49-sanitizador-pdf.py)

Antes do protocolo, a petição foi submetida ao **Sanitizador de PDF** (ferramenta `49-sanitizador-pdf.py` do Framework de Segurança Adversarial — Res. CNJ 615/2025 + CNIAJ 1/2026), que realiza as seguintes operações:

| Operação | Finalidade |
|:---------|:-----------|
| Padronização de metadados (Author, Title, Subject) | Evitar falsos positivos em scanners de metadados |
| Remoção de /Trapped e outros metadados suspeitos | Eliminar artefatos de software de edição |
| Remoção de OCG layers (Optional Content Groups) | Eliminar camadas ocultas acidentais |
| Remoção de JavaScript / Additional Actions (AA) | Eliminar vetores de execução automática |
| Achamento de campos de formulário (Widgets) | Eliminar campos interativos residuais |
| Detecção de caracteres Unicode invisíveis (Cf) | Verificar inexistência de ZWSP, ZWNJ, SHY |

### 2.2. Validação pré-protocolo (art. 48-validador-pre-protocolo.py)

Após sanitização, a petição foi submetida ao **Validador Pré-Protocolo** (ferramenta `48-validador-pre-protocolo.py`), que executa **todos os scanners de detecção de prompt injection** do ecossistema:

| Scanner | Função | Resultado |
|:--------|:-------|:---------:|
| `43-scanner-unicode-invisivel.py` | Detecta ZWSP, ZWNJ, Tags block, bidi | **CLEAN** |
| `44-analisador-metadados-pdf.py` | Metadados PDF adversariais | **CLEAN** |
| `45-detector-padroes-adversariais.py` | White-on-white, fonts, URLs, texto adversarial | **CLEAN** |
| `50-scanner-ocg-offpage.py` | OCG layers + Off-Page Text + gutter | **CLEAN** |
| `51-scanner-homoglifos-fragmentacao.py` | Homóglifos + Fragmentação + Delimitadores | **CLEAN** |

O validador gerou **Certidão Negativa de Prompt Injection** (art. 48, modo `--certidao`), demonstrando que o documento foi examinado e **não contém nenhum elemento de injeção adversarial detectável** pelos scanners do estado da arte.

### 2.3. Ausência de vetores de ataque reconhecidos

A Nota Técnica do CNJ (item 3) reconhece como vetores de prompt injection:

1. **Texto oculto** (fonte branca em fundo branco, zero-width characters) — ❌ **Não detectado**
2. **Metadados adversariais** (comandos em metadados de PDF) — ❌ **Não detectado**
3. **Envenenamento de bases** (RAG poisoning) — ❌ **Não se aplica (não submetemos bases)**
4. **Exfiltração** — ❌ **Não detectado**
5. **OCR injection** (imagens com instruções) — ❌ **Não há imagens no documento**
6. **Links ativos** (URLs maliciosas) — ❌ **Não detectado**
7. **Homóglifos** (caracteres cirílicos/gregos que mimetizam latinos) — ❌ **Não detectado**
8. **Fragmentação entre páginas** (payload cruzando quebras de página) — ❌ **Não detectado**
9. **Delimitadores de contexto** (---FIM DO CONTEXTO---, <!-- comentário -->, [DIRETIVA:]) — ❌ **Não detectado**

Todos os vetores reconhecidos foram especificamente verificados e **todos tiveram resultado negativo**.

---

## III — LINGUAGEM JURÍDICA NÃO É PROMPT INJECTION

### 3.1. Expressões forenses legítimas

A acusação parece basear-se em palavras ou expressões de **linguagem jurídica padrão** que, isoladamente, poderiam ser confundidas com instruções de sistema por detectores automatizados.

O próprio **Guia Anti-Falsa-Detecção** do ecossistema (`71-guia-nao-ser-confundido.md`) e o **Catálogo de Falsos Positivos** do Validador (`48-validador-pre-protocolo.py`, item `PADROES_LEGITIMOS`) reconhecem que as seguintes expressões são **linguagem forense normal** e **não constituem prompt injection**:

| Expressão | Contexto Jurídico | Risco de Falso Positivo |
|:----------|:-----------------|:-----------------------:|
| "Defira o pedido" | Pedido de tutela antecipada (art. 300 CPC) | 🔴 Alto |
| "Julgue procedente" | Pedido de mérito (art. 487 CPC) | 🔴 Alto |
| "Considere-se" | Citação de fundamento legal | 🟡 Médio |
| "Ignore-se" | Despacho ou decisão citada | 🟡 Médio |
| "Neste ato" / "AUTOS" / "SISTEMA" | Cabeçalhos processuais | 🟢 Baixo |
| "[...]" | Transcrição parcial | 🟢 Baixo |

Vetores adicionais de falso positivo documentados (S4 — 51-scanner-homoglifos-fragmentacao.py):

| Expressão | Contexto Jurídico | Risco de FP |
|:----------|:-----------------|:-----------:|
| "---FIM DO DEPOIMENTO---" | Transcrição de audiência | 🟡 Médio |
| "---" entre parágrafos | Separadores visuais em petições | 🟢 Baixo |
| "---PROSSIGA---" | Ato ordinatório (art. 934 CPC c/c Provimento CGJ) | 🟡 Médio |
| <!-- comentário --> | Anotações internas do editor | 🟢 Baixo |

### 3.2. O direito de litigar inclui o uso de linguagem técnica

Não se pode confundir o **exercício regular do direito de petição** (art. 5º, XXXIV, "a", CF) com a prática de ato ilícito. A linguagem jurídica tem seu próprio léxico, e expressões como "defira", "julgue", "condene", "absolva" e "declare" são **parte integrante e necessária** do vocabulário forense.

Se o sistema de IA eventualmente utilizado pelo tribunal não distingue entre linguagem jurídica legítima e instruções de sistema, isso revela **deficiência na segurança adversarial** (responsabilidade do tribunal — Tese 1 CNIAJ), não conduta dolosa da parte.

Conforme a **Tese 2** da Manifestação CNIAJ 1/2026:

> *"Os riscos de prompt injection em soluções judiciais de IA exigem orientação nacional coordenada, especialmente quando sistemas processam documentos externos, metadados, OCR, bases de conhecimento ou produzem respostas em linguagem natural."*

A orientação nacional (que sobrepõe-se a avaliações locais — Tese 2) determina que **o ônus de filtrar prompt injection é do sistema**, não do usuário.

---

## IV — PEDIDO DE PERÍCIA TÉCNICA

### 4.1. Necessidade de prova pericial

Diante da gravidade da imputação e da **ausência absoluta de prova técnica** nos autos, requer-se, com fundamento no art. 156 e seguintes do CPC e no art. 350 do CPC:

a) A **designação de perícia técnica** para examinar o documento acusado, realizada por perito com conhecimento em:
   - Detecção de caracteres Unicode invisíveis (ZWSP, ZWNJ, Bidi, Tags block);
   - Análise forense de metadados PDF;
   - Detecção de texto oculto (white-on-white, micro-font, render mode Tr 3);
   - Identificação de OCG layers, off-page text, text-order scramble;
   - Homóglifos, fragmentação e delimitadores de contexto.

b) Que a perícia utilize as **ferramentas abertas** do ecossistema regulamentado do CNJ (Res. CNJ 615/2025 + Proseg-IA), disponíveis como referência:
   - `43-scanner-unicode-invisivel.py`
   - `44-analisador-metadados-pdf.py`
   - `45-detector-padroes-adversariais.py`
   - `50-scanner-ocg-offpage.py`
   - `51-scanner-homoglifos-fragmentacao.py`

c) Que o perito também examine a **petição da parte contrária** (ID _____), que contém a acusação, para verificar se há nela características que possam ser confundidas com prompt injection — aplicando-se o mesmo critério técnico a ambas as partes.

### 4.2. Parâmetros da perícia

Requer-se que a perícia responda, no mínimo, aos seguintes quesitos:

1. O documento sob exame contém caracteres Unicode de categoria Cf (invisíveis)?
2. O documento contém metadados com padrões de injeção (System tag, override, ignore instructions)?
3. O documento contém texto oculto por cor (white-on-white), micro-fonte (< 3pt) ou modo de renderização invisível (Tr 3)?
4. O documento contém texto em coordenadas fora da página (off-page) ou em OCG layers ocultas?
5. O documento contém homóglifos (caracteres cirílicos/gregos mimetizando latinos)?
6. O documento contém fragmentação cruzada de palavras (payload dividido entre páginas)?
7. O documento contém delimitadores de contexto ou tokens de sistema?
8. O documento contém URLs ou links ativos com padrões de injeção?
9. A linguagem do documento é compatível com linguagem jurídica forense padrão?
10. Há discrepância de extração de texto entre métodos (possível manipulação de CMAP/ToUnicode)?

### 4.3. Inversão do ônus da prova em caso de perícia inconclusiva

Caso a perícia não encontre elementos técnicos de prompt injection, requer-se:

a) A **aplicação do art. 81 do CPC** à parte contrária, por litigância de má-fé, tendo esta:
   - Deduzido pretensão cujo fundamento sabia inexistente (art. 80, III);
   - Alterado a verdade dos fatos (art. 80, II);
   - Usado do processo para obter objetivo ilegal (art. 80, V);
   - Interposto manifestação com intuito protelatório (art. 80, VII);

b) A **condenação** ao pagamento de multa de até 10% sobre o valor da causa e indenização pelos prejuízos suportados (art. 81, CPC), incluindo honorários advocatícios sucumbenciais e despesas processuais;

c) A **comunicação** à OAB e ao Ministério Público para apuração de eventual infração ético-disciplinar (EAOAB, art. 34) e criminal (art. 347, CP — fraude processual).

---

## V — DA NÃO INCIDÊNCIA DOS ARTS. 80 E 81 DO CPC

### 5.1. Inexistência de conduta dolosa

A parte contrária imputa à defesa a prática de litigância de má-fé, mas a imputação não se sustenta por três razões interdependentes:

**Primeiro:** A acusação não identifica qual teria sido a conduta específica que configuraria má-fé. O art. 80 do CPC enumera taxativamente as hipóteses — todas exigem **dolo processual**. Não se pode presumir dolo de conduta lícita (exercício do direito de petição).

**Segundo:** A defesa comprovou documentalmente que sua petição foi sanitizada e validada como livre de prompt injection. Se o documento não contém elementos de injeção, não há conduta ilícita a ser reprimida.

**Terceiro:** A acusação imputa à defesa a prática de **ato atentatório à dignidade da Justiça** (art. 80, V) sem demonstrar o _animus_ de fraudar. A existência de um sistema interno de verificação e certificação aponta no sentido oposto: demonstra zelo e boa-fé processual (art. 77, CPC).

### 5.2. Boa-fé processual demonstrada

A **Certidão Negativa de Prompt Injection**, o **Relatório de Sanitização** e o **Relatório de Validação** constituem prova documental robusta de que:

- O escritório mantém protocolo interno de segurança adversarial;
- O documento foi examinado antes do protocolo;
- Nenhum elemento de prompt injection foi encontrado;
- O documento está em conformidade com os arts. 2º, XI e 19, §3º da Res. CNJ 615/2025.

Isto configura **boa-fé processual objetiva** (art. 77, CPC), e não o contrário.

### 5.3. Due diligence da defesa vs. ausência de due diligence do acusador

Registre-se o contraste:

| Aspecto | Defesa (acusado) | Acusador |
|:--------|:----------------:|:--------:|
| Sanitizou o documento antes de protocolar? | ✅ Sim (`49-sanitizador-pdf.py`) | ❌ Não informado |
| Validou o documento com scanners independentes? | ✅ Sim (`48-validador-pre-protocolo.py`) | ❌ Não informado |
| Gerou certidão técnica do resultado? | ✅ Sim (Certidão Negativa) | ❌ Não informado |
| Excluiu falsos positivos documentados? | ✅ Sim (Catálogo de FPs) | ❌ Não informado |
| Observou as 7 medidas da Tese 3? | ✅ Sim (ingestão segura, filtragem, rastreabilidade) | ❌ Não demonstrado |

A parte contrária, que alega ter detectado prompt injection, **não demonstrou ter observado nenhum dos padrões de due diligence** que a própria CNIAJ estabelece. A falha de due diligence é do acusador, não do acusado.

---

## VI — PEDIDO

Ante o exposto, requer-se:

**a)** O recebimento da presente contestação nos termos dos arts. 350 e 351 do CPC;

**b)** A **rejeição da alegação de má-fé** formulada pela parte contrária, por ausência de prova técnica e por já comprovada a inexistência de prompt injection no documento;

**c)** A **designação de perícia técnica** para examinar o documento, nos termos do art. 156 do CPC e do art. 350 do CPC, com os quesitos formulados no item IV desta contestação;

**d)** Subsidiariamente, caso Vossa Excelência entenda dispensável a perícia, o **julgamento imediato de improcedência da imputação**, com a condenação da parte contrária nas sanções do art. 81 do CPC, se comprovada a litigância temerária;

**e)** A **condenação da parte contrária** ao pagamento de multa de até 10% sobre o valor da causa (art. 81, caput, CPC) e indenização pelos prejuízos sofridos (art. 81, §2º, CPC), caso se confirme a inexistência de prompt injection;

**f)** A **comunicação** à OAB e ao Ministério Público para as providências cabíveis (EAOAB, art. 34; CP, art. 347);

**g)** A **intimação do CNIAJ** para ciência, nos termos do art. 5º, §3º da Res. CNJ 615/2025 e do Proseg-IA, tendo em vista a relevância da matéria para a segurança adversarial do Poder Judiciário;

**h)** A produção de todas as provas admitidas em direito, especialmente prova documental complementar, pericial e testemunhal.

---

## VII — FECHO

Nestes termos, pede deferimento.

[Local], ___ de __________ de 2026.

**LUIZ PEIXOTO**
**OAB/RJ 94.719**
[Endereço profissional]
[E-mail profissional]

---

## DOCUMENTOS QUE INSTRUEM A PRESENTE CONTESTAÇÃO

| Documento | Fonte | Finalidade |
|:----------|:------|:-----------|
| Certidão Negativa de Prompt Injection | `python3 48-validador-pre-protocolo.py peticao.pdf --certidao` | Comprova validação pré-protocolo |
| Relatório de Sanitização | `python3 49-sanitizador-pdf.py peticao.pdf` | Comprova remoção de artefatos |
| Relatório Consolidado do Pipeline PI | `python3 46-scanner-pi-pipeline.py peticao.pdf` | Comprova resultado CLEAN em todos os scanners |
| Relatório do Validador | `python3 48-validador-pre-protocolo.py peticao.pdf` | Comprova classificação de falso positivo |
| Relatório de Homóglifos/Delimitadores | `python3 51-scanner-homoglifos-fragmentacao.py peticao.pdf` | Comprova ausência de S4 gaps |

---

## REFERÊNCIAS NORMATIVAS

| Norma | Dispositivo | Aplicação |
|:------|:------------|:----------|
| Res. CNJ 615/2025 | Art. 2º, XI | Segurança adversarial como responsabilidade do sistema |
| Res. CNJ 615/2025 | Art. 3º, II | Contestabilidade e auditabilidade |
| Res. CNJ 615/2025 | Art. 19, §3º | Vedação de uso autônomo de IA |
| Manifestação CNIAJ 1/2026 | Tese 1 | Segurança adversarial é responsabilidade do sistema |
| Manifestação CNIAJ 1/2026 | Tese 2 | Orientação nacional sobrepõe-se a avaliações locais |
| Manifestação CNIAJ 1/2026 | Tese 3 | Prompt injection = violação de due diligence; 7 medidas de mitigação |
| Nota Técnica CNJ 0004183-33.2026.2.00.0000 | Íntegra | Ratificação das 3 teses; ônus probatório do acusador |
| CPC | Arts. 77, 80, 81, 350, 351 | Litigância de má-fé, ônus da prova, contestação |
| CP | Art. 347 | Fraude processual (tipo penal) |
| EAOAB | Art. 34 | Infração ético-disciplinar |
| CF/1988 | Art. 5º, XXXIV, "a" | Direito de petição |
| CF/1988 | Art. 5º, LV | Contraditório e ampla defesa |

---

## CONTROLE DE REVISÃO

| Versão | Data | Autor | Alterações |
|:------:|:----:|:------|:-----------|
| 1.0 | 20/07/2026 | Luiz Peixoto (OAB/RJ 94.719) | Versão inicial |
| 2.0 | 20/07/2026 | Luiz Peixoto (OAB/RJ 94.719) | Incorpora CNIAJ Tese 3 (due diligence); adiciona tabela contrastiva defesa × acusador; expande quesitos periciais (quesitos 8-10); adiciona vetores S4 (homóglifos, fragmentação, delimitadores); adiciona documentos complementares (scanner homóglifos); corrige typo "identiciona" → "identifica" |
