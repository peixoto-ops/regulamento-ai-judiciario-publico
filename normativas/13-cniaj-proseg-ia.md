# Manifestação Técnica CNIAJ nº 1/2026 — Proseg-IA

> **Propósito:** Transcrição, análise e classificação da Manifestação Técnica CNIAJ 1/2026 e do Programa de Segurança Adversarial (Proseg-IA).
> **Data:** 26/jul/2026
> **Fonte:** ConJur (28/mai/2026), TRF3 (02/jun/2026), Nota Técnica CNJ 0004183-33.2026.2.00.0000 (09/jun/2026), Migalhas
> **Status:** ✅ Completo (S1)

---

## 1. Contexto

### 1.1 Linha do Tempo

| Data | Evento |
|:----:|:-------|
| 27/mai/2026 | CNIAJ aprova Manifestação Técnica CNIAJ 1/2026 |
| 27/mai/2026 | CNIAJ aprova criação do Proseg-IA |
| 09/jun/2026 | Plenário do CNJ ratifica por unanimidade (Nota Técnica 0004183-33.2026.2.00.0000) |
| 10/jun/2026 | Publicação oficial da Nota Técnica |
| 24/abr/2026 | IAJus 2026 — Sinapses 2.0 lançado |

### 1.2 Fatos Motivadores

Os episódios que precipitaram a manifestação:

1. **TRT-8 / 3ª Vara do Trabalho de Parauapebas/PA (maio/2026):** Duas advogadas inseriram comando oculto em fonte branca sobre fundo branco em petição inicial. O sistema **Galileu** (ferramenta nacional de IAGen do CSJT) detectou, alterou a cor da fonte e expôs a mensagem. O juiz aplicou multa solidária de 10% sobre o valor da causa (~R$ 84 mil). A OAB/PA suspendeu cautelarmente as profissionais por 30 dias.

2. **STJ (maio/2026):** Petições com prompt injection identificadas no acervo. Inquérito policial instaurado. **STJ Logos** detectou as tentativas com suas camadas de segurança.

3. **TJSP (maio/2026):** Juiz cível identificou prompt injection em petição contra instituição bancária.

4. **Vincent/vLex:** Vulnerabilidade demonstrada — instruções ocultas geravam HTML/JavaScript malicioso executado no navegador.

---

## 2. Manifestação Técnica CNIAJ 1/2026

### 2.1 Estrutura do Documento

A Manifestação Técnica CNIAJ 1/2026 é o **primeiro instrumento nacional de orientação** sobre segurança adversarial no Judiciário brasileiro. Foi elaborada pelo CNIAJ com apoio do Departamento de TI do CNJ e do Programa Conecta.

### 2.2 Reconhecimento do Risco

A manifestação **valida expressamente** que:

- **Prompt injection é risco real e concreto**, não teórico
- Documentos processuais (petições, anexos, metadados, OCR) podem conter comandos ocultos
- Dados de bases externas e conhecimento também são vetores de ataque
- Dois cenários críticos: (i) vazamento de informações sensíveis; (ii) manipulação do comportamento da IA

### 2.3 Diretrizes Recomendadas

| Diretriz | Descrição | Aplicação Prática |
|:---------|:----------|:------------------|
| **Ingestão segura de documentos** | Todo documento judicial tratado como potencialmente não confiável | Separar texto visível de conteúdo suspeito |
| **Pré-processamento** | Camada autônoma de tratamento prévio dos dados antes da IA | Sanitização de Unicode, metadados |
| **Filtragem de saída** | Bloquear respostas indevidas ou incompatíveis | Pós-processamento do output da IA |
| **Segregação de conteúdo suspeito** | Separar metadados, textos invisíveis, anexos | Classificação prévia |
| **Rastreabilidade** | Registro detalhado de operações | Logs auditáveis |
| **Vinculação a fontes** | Respostas vinculadas às fontes utilizadas | Citação de documentos-fonte |
| **Supervisão humana** | Revisão proporcional ao risco | Magistrado como gatekeeper final |

### 2.4 Teses Fixadas (aprovadas pelo Plenário do CNJ)

A Nota Técnica 0004183-33.2026.2.00.0000 (Rel. Cons. Rodrigo Badaró, 09/jun/2026) fixou 3 teses vinculantes:

> **Tese 1:** "A segurança adversarial de sistemas de inteligência artificial integra a governança da IA no Poder Judiciário e constitui componente necessário da segurança da informação e da confiança pública na prestação jurisdicional."

> **Tese 2:** "Os riscos de prompt injection em soluções judiciais de IA exigem orientação nacional coordenada, especialmente quando sistemas processam documentos externos, metadados, OCR, bases de conhecimento ou produzem respostas em linguagem natural."

> **Tese 3:** "A mitigação de vulnerabilidades adversariais demanda ingestão segura de documentos, segregação de conteúdo suspeito, tratamento dos autos como dados não confiáveis, filtragem de saída, rastreabilidade, logs auditáveis, capacitação e supervisão humana significativa."

**📌 Relevância:** Estas teses foram aprovadas por unanimidade pelo Plenário do CNJ, presidido pelo Min. Edson Fachin. Têm força de orientação nacional.

---

## 3. Proseg-IA — Programa de Segurança Adversarial

### 3.1 O que é

O **Programa de Segurança Adversarial para Sistemas de Inteligência Artificial do Poder Judiciário Brasileiro (Proseg-IA)** é uma **frente permanente** para lidar com riscos de manipulação no uso de IA pelo Judiciário.

### 3.2 Estrutura

| Componente | Descrição |
|:-----------|:----------|
| Natureza | Programa estruturante permanente |
| Vinculação | CNIAJ + DTI/CNJ + Programa Conecta |
| Abrangência | Todos os tribunais e conselhos |
| Objetivo | Política nacional de proteção contra ataques adversariais |
| Integração | Sinapses (inventário), Justiça [+Segura] (trilha executiva) |

### 3.3 Eixos de Atuação

| Eixo | Descrição |
|:-----|:----------|
| **Prevenção** | Diretrizes de ingestão segura, pré-processamento, segregação |
| **Detecção** | Monitoramento contínuo, logs, alertas automáticos |
| **Mitigação** | Filtros de saída, segregação de conteúdo suspeito |
| **Auditoria** | Rastreabilidade, logs auditáveis, trilhas de verificação |
| **Capacitação** | Treinamento de magistrados e servidores |
| **Resposta a incidentes** | Protocolo de comunicação (72h — art. 42, Res. 615) |

### 3.4 Sistemas com Proteção Adversarial Conhecida

| Sistema | Tribunal | Proteção |
|:--------|:---------|:---------|
| **Galileu** | CSJT (Justiça do Trabalho) | Detecção de fonte oculta, alerta automático, bloqueio |
| **STJ Logos** | STJ | 3 camadas de segurança (pré-processamento, isolamento, revisão) |
| **LIA3R** | TRF3 | Detecção de prompt injection, capacitação obrigatória de usuários |
| **Sinapses 2.0** | CNJ | Inventário + avaliação de exposição a riscos adversariais |

---

## 4. Documentos Conexos

### 4.1 Nota Técnica CIJMG 19/2026 (TJMG)

Publicada simultaneamente à CNIAJ 1/2026. Diferencia prompt injection de "alucinações" de IA:

| Característica | Alucinação (erro) | Prompt Injection (dolo) |
|:---------------|:-----------------:|:----------------------:|
| Natureza | Erro não intencional | Ação intencional e dolosa |
| Enquadramento | Uso negligente | Fraude processual |
| Consequência | Correção do sistema | Litigância de má-fé + ato atentatório + crime |

### 4.2 Nota Técnica TJSC (jun/2026)

"Prompt Injection em Ferramentas de IA Generativa: diretrizes de prevenção e plano de ação no PJSC."

---

## 5. Conexão com as 3 Frentes

### 🔴 Frente 1 — Impugnação

| Art. Res. 615 | Relação com Proseg-IA | Tese |
|:-------------:|:---------------------|:-----|
| Art. 2º, V | Supervisão humana é a primeira linha de defesa contra prompt injection | Se o sistema não tem proteção contra PI, a supervisão humana foi comprometida |
| Art. 2º, XI | Segurança da informação = segurança adversarial | **Violação do Proseg-IA = violação do art. 2º, XI** |
| Art. 13, V | Logs obrigatórios são base do Proseg-IA | Sem logs, não há como auditar tentativas de PI |
| Art. 19, §3º, IV | Vedação de LLM privada para dados sigilosos | PI em sistema não corporativo é mais grave |
| Art. 30 | Compartilhamento vedado | PI pode exfiltrar dados não anonimizados |
| Art. 42 | Evento adverso → 72h para comunicar | **Se tribunal não comunica tentativa de PI, viola art. 42** |

### 🟡 Frente 2 — Prompt Injection

| Documento | Relação |
|:----------|:--------|
| CNIAJ 1/2026 | **Marco normativo da segurança adversarial.** Valida todas as técnicas de detecção. |
| Proseg-IA | **Frente permanente de resposta.** Determina ingestão segura, pré-processamento, filtragem. |
| Nota Técnica CNJ (09/jun) | **3 teses vinculantes.** Fundamenta exigência de medidas de segurança. |
| CIJMG 19/2026 | **Diferenciação dolo/erro.** Base para litigância de má-fé. |

### 🟢 Frente 3 — Detecção IA

| Instrumento | Relação |
|:------------|:--------|
| Art. 19, §6º | Menção de IA na decisão é faculdade, mas registro automático é obrigatório |
| Art. 21, §2º | Logs de uso de IA são obrigatórios |
| Proseg-IA | Sistemas com detecção adversarial (Galileu, Logos) podem identificar uso indevido |

---

## 6. Estratégia Processual

### 6.1 Provocar o CNIAJ

Base legal: Res. 615, art. 5º, §3º + art. 9º, §3º + art. 16, VIII

Passos:
1. Identificar indícios de prompt injection em decisão ou petição adversária
2. Peticionar ao CNIAJ requerendo auditoria do sistema de IA utilizado
3. Fundamento: Proseg-IA + Manifestação Técnica CNIAJ 1/2026
4. Requerer acesso aos relatórios de auditoria (art. 12, VIII)

### 6.2 Impugnar Decisão com Suspeita de PI

Se a decisão foi influenciada por prompt injection:

1. Art. 19, §3º, II — Uso como instrumento autônomo
2. Art. 10, I — Revisão humana impossibilitada
3. Art. 42 — Evento adverso não comunicado
4. CIJMG 19/2026 — Fraude processual → litigância de má-fé (art. 80, CPC)

### 6.3 Documentar para Impugnação

| Evidência | Onde buscar | Base legal |
|:----------|:------------|:-----------|
| Logs de operação do sistema | Tribunal (requerer via art. 12, VIII) | Art. 13, V |
| Relatório de auditoria | Sinapses / tribunal | Art. 12, I |
| AIA do sistema | Sinapses (se alto risco) | Art. 14 |
| Registro de uso de IA | Sistema interno do tribunal | Art. 19, §6º + 21, §2º |

---

## 7. Referências

- Manifestação Técnica CNIAJ 1/2026 (PDF, CNJ)
- Nota Técnica 0004183-33.2026.2.00.0000 (Rel. Badaró, 09/jun/2026)
- Nota Técnica CIJMG 19/2026 (TJMG)
- ConJur, 28/mai/2026: "Comitê aprova medidas para ampliar a segurança da IA no Judiciário"
- TRF3, 02/jun/2026: "CNJ e TJMG publicam Notas Técnicas sobre riscos de manipulação"
- Res. CNJ 615/2025
- Res. CNJ 674/2026 (composição CNIAJ)
