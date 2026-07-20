# Catálogo Sinapses — Mapeamento de Sistemas de IA no Judiciário

> **Propósito:** Mapeamento da plataforma Sinapses, sistemas de IA cadastrados e lacunas de transparência.
> **Data:** 26/jul/2026
> **Status:** ✅ Completo (S1) — Parcial (depende de consulta pública ao Sinapses)

---

## 1. O Que é o Sinapses

Instituído pela **Res. CNJ 332/2020** (mantido e regulado pela **Res. CNJ 615/2025**), o Sinapses é a plataforma nacional de:

- Armazenamento de modelos de IA
- Treinamento supervisionado
- Controle de versionamento
- Distribuição
- Auditoria

A gestão dos modelos é descentralizada (cada tribunal). O DTI/CNJ mantém a plataforma.

### 1.1 Sinapses 2.0

| Informação | Dado |
|:-----------|:-----|
| Lançamento | 24/abr/2026 (IAJus 2026) |
| Novidades | Inventário de exposição a riscos adversariais (integrado ao Proseg-IA) |
| Base legal | Res. 615, arts. 23-25 |

---

## 2. Panorama Quantitativo

### 2.1 Números Gerais (Fontes: UNDP, CNJ, TJPA)

| Indicador | Valor | Fonte |
|:----------|:-----:|:------|
| Modelos de IA ativos | ~150 | UNDP/CNJ (2026) |
| Tribunais/Conselhos participantes | 29 | TJPA (2026) |
| Órgãos com IA em funcionamento (FGV, 2021) | 47 | FGV/ENAjus |
| Sistemas catalogados (FGV, 2021) | 64 | FGV/ENAjus |
| Modelos ativos (UNDP) | ~150 | UNDP (2026) |

**📌 Observação:** Houve crescimento expressivo de 64 (2021) para ~150 (2026). O catálogo público do Sinapses (art. 25) deve conter a relação completa.

### 2.2 Distribuição por Risco

| Categoria | Quantidade | % estimado |
|:----------|:----------:|:----------:|
| Alto risco (AR1-AR5) | N/D (Sinapses não publica) | ? |
| Baixo risco (BR1-BR8) | N/D | ? |
| Não classificado | N/D | ? |

**⚠️ Problema:** O CNJ ainda não publicou a relação discriminada por grau de risco, como exigido pelo art. 25, Res. 615.

---

## 3. Sistemas Conhecidos (Mapeamento Público)

### 3.1 Sistemas Nacionais / Multi-Tribunal

| Sistema | Tribunal | Função | Risco Provável | Fonte |
|:--------|:---------|:-------|:--------------:|:------|
| **Sinapses** | CNJ | Plataforma de IA | — | Res. 332/2020 |
| **STJ Logos** | STJ | IAGen para análise processual | AR4 + BR4 | STJ |
| **Galileu** | CSJT | IAGen trabalhista (nacional) | AR4 + BR4 | CSJT |
| **LIA3R** | TRF3 | IAGen 3ª Região | AR4 + BR4 | TRF3 |
| **Sócrates** | TJMG | IA para análise processual | BR2 | TJMG |
| **Ártemis** | TJRO | IA para execução fiscal | BR1 | TJRO |
| **Judiciário +Segura** | CNJ | Programa segurança cibernética | — | CNJ |

### 3.2 Sistemas por Tribunal (Exemplos)

| Tribunal | Sistema(s) | Função |
|:---------|:-----------|:-------|
| STJ | Logos, Athos, Sócrates (1ª fase) | Análise de recursos, admissibilidade |
| TST | Jurisprudência IA | Classificação de jurisprudência |
| TRF3 | LIA3R | IAGen para servidores e magistrados |
| TRT-8 | Galileu | IAGen trabalhista |
| TJMG | Sócrates, CIJMG 19/2026 | Gestão processual + nota técnica PI |
| TJSP | Projeto IA TJSP (2026) | Julgamento, gestão |
| TJRO | Ártemis | Execução fiscal |
| TJPA | (participante Sinapses) | Modelos locais |
| TRF1 | Sinapses | Gestão processual |
| TRF4 | (não identificado publicamente) | — |

### 3.3 Classificação de Risco Estimada

| Sistema | Classificação Est. | Fundamento |
|:--------|:------------------:|:-----------|
| **STJ Logos** (análise de recursos) | **AR4** | Formulação de juízos conclusivos sobre norma |
| **Galileu** (IAGen trabalhista) | **AR4** | Formulação de juízos conclusivos |
| **LIA3R** (minutas) | **BR4** | Produção de textos de apoio com supervisão |
| **Athos** (admissibilidade) | **AR4** | Triagem de recursos = juízo conclusivo |
| **Sócrates** (análise) | **BR2** | Detecção de padrões, sem valoração |
| **Ártemis** (execução) | **BR1** | Atos ordinatórios supervisionados |

**⚠️ Nota:** A classificação é ESTIMADA. O CNJ não publicou a classificação oficial de cada sistema no catálogo público.

---

## 4. Análise de Lacunas

### 4.1 Lacunas de Transparência

| Lacuna | Base Legal | Impacto |
|:-------|:-----------|:--------|
| Catálogo público não discrimina por risco | Art. 25, Res. 615 | **Impossível saber quais sistemas são AR4** |
| Sumários públicos de AIA não disponíveis | Art. 24, §1º | Advogados não podem verificar conformidade |
| Registro de uso de IA nos logs não é auditável externamente | Art. 19, §6º | **Sem transparência sobre uso concreto** |
| Relatórios de auditoria não são públicos | Art. 12, VIII | Só acessíveis mediante requerimento |

### 4.2 Lacunas de Supervisão

| Lacuna | Risco |
|:-------|:------|
| Autoavaliação de risco pelo tribunal (art. 9º, §1º) | Tribunal pode classificar AR4 como BR para evitar auditoria |
| CNIAJ com composição majoritariamente interna ao Judiciário | Sociedade civil e OAB têm voz, não voto (art. 15, §3º) |
| Sem prazo para publicação do catálogo discriminado | Art. 25 não fixa data |

### 4.3 Lacunas de Segurança

| Lacuna | Risco |
|:-------|:------|
| Adesão ao Proseg-IA é voluntária? | Tribunais podem não implementar as 7 medidas |
| Sem protocolo vinculante de auditoria | Art. 41 → CNIAJ "estabelecerá" (futuro) |
| Sinapses não audita modelos — só armazena | Gestão é de cada tribunal |

---

## 5. Estratégia de Acesso à Informação

### 5.1 Pedidos com Base na Res. 615

| Informação | Base Legal | Órgão | Prazo |
|:-----------|:-----------|:------|:-----:|
| Relação completa de sistemas no Sinapses | Art. 25 | CNJ (site) | Já deveria estar disponível |
| Classificação de risco de cada sistema | Art. 25, §1º | CNJ | 12 meses |
| AIA de sistemas de alto risco | Art. 24, §1º | Tribunal dono do sistema | Mediante requerimento |
| Relatórios de auditoria | Art. 12, VIII | Tribunal | Mediante requerimento (OAB/Advogado) |
| Logs de operação (caso concreto) | Art. 13, V | Tribunal | Mediante requerimento |

### 5.2 Pedidos com Base na LAI (Lei 12.527/2011)

Se o tribunal negar acesso com base na Res. 615, usar a LAI que tem prazo mais curto (20 dias, prorrogável por 10).

---

## 6. Perguntas-Chave para o CNIAJ

1. Quantos sistemas de IA estão cadastrados no Sinapses com classificação AR4 (juízos conclusivos)?
2. Quantos sistemas de IA em operação nos tribunais brasileiros produzem minutas de decisão (BR4)?
3. Quantos tribunais implementaram as 7 medidas da Tese 3 da Nota Técnica sobre PI?
4. Quantos eventos adversos de prompt injection foram comunicados ao CNIAJ (art. 42)?
5. Qual a data de publicação do catálogo discriminado por grau de risco (art. 25)?

---

## 7. Referências

- Res. CNJ 332/2020 (criação Sinapses)
- Res. CNJ 615/2025, arts. 4º, III; 22-25
- UNDP Brasil: "Plataforma Sinapses reúne 150 modelos de IA" (2026)
- TJPA: "Sinapses possui cerca de 150 modelos de IA ativos" (2026)
- FGV/ENAjus: "A Plataforma Sinapses e a Continuidade dos Modelos de IA" (2021)
- CNJ: IAJus 2026 — lançamento Sinapses 2.0
