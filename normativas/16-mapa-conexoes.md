# Mapa de Conexões Normativas

> **Propósito:** Mapa integrado dos instrumentos normativos que regem IA no Judiciário brasileiro, suas interconexões, hierarquia e aplicação nas 3 frentes de atuação.
> **Data:** 26/jul/2026
> **Status:** ✅ Completo (S1)

---

## 1. Hierarquia Normativa

```
Constituição Federal (art. 5º — devido processo, ampla defesa, contraditório)
└── Tratados Internacionais (Pacto S. José, art. 8º)
    └── Leis Federais
        ├── CPC (arts. 77, 80, 81 — boa-fé, litigância de má-fé)
        ├── CP (arts. 163, 171, 347 — crimes)
        ├── LGPD (Lei 13.709/2018 — proteção de dados)
        ├── LAI (Lei 12.527/2011 — acesso à informação)
        ├── LOMAN (LC 35/1979 — magistratura)
        └── Marco Civil da Internet (Lei 12.965/2014)
            └── Atos Infralegais
                ├── Res. CNJ 615/2025 (norma central)
                │   ├── Anexo — Classificação de Riscos (AR1-AR5, BR1-BR8)
                │   ├── Art. 15 → CNIAJ
                │   └── Art. 24 → Sinapses
                ├── Res. CNJ 674/2026 (composição CNIAJ)
                ├── Res. CNJ 396/2021 (incidentes de segurança)
                ├── Manifestação Técnica CNIAJ 1/2026
                │   └── Proseg-IA (Programa de Segurança Adversarial)
                ├── Nota Técnica CNJ 0004183-33.2026.2.00.0000 (3 Teses)
                ├── NT CIJMG 19/2026 (TJMG — dolo/erro)
                ├── NT TJSC (diretrizes PI)
                └── Portaria CNJ 270/2025 (membros CNIAJ)
                    └── Normas Anteriores (Revogadas)
                        └── Res. CNJ 332/2020 (revogada pela 615)
```

---

## 2. Matriz Norma × Frente

| Instrumento | 🟥 Impugnação | 🟨 PI | 🟩 Detecção IA | 🟦 Governança |
|:------------|:-------------:|:-----:|:--------------:|:-------------:|
| CF/88 (art. 5º) | 🔴🔴 | | 🟩 | |
| CPC (arts. 77, 80, 81) | 🔴 | 🟨🟨 | | |
| CP (arts. 163, 171, 347) | | 🟨🟨 | | |
| LGPD | 🔴 | 🟨 | | 🟦 |
| LAI | 🔴 | | | |
| Res. 615/2025 (integral) | 🔴🔴🔴 | 🟨 | 🟩🟩 | 🟦🟦 |
| Res. 615 — Anexo (AR/BR) | 🔴🔴🔴 | | 🟩🟩 | 🟦 |
| CNIAJ 1/2026 | 🔴 | 🟨🟨🟨 | | 🟦 |
| Proseg-IA | 🔴 | 🟨🟨🟨🟨 | | 🟦 |
| Nota Técnica CNJ (3 Teses) | 🔴🔴 | 🟨🟨🟨 | 🟩 | 🟦 |
| CIJMG 19/2026 | 🔴 | 🟨🟨 | | |
| Sinapses | | | 🟩 | 🟦 |

---

## 3. Conexões por Frente

### 🔴 Frente 1 — Impugnação Epistemológica

**Marco principal:** Res. CNJ 615/2025, arts. 2º, V; 3º, V e VII; 10, I; 19, §3º, II

**Instrumentos de apoio:**
- Manifestação CNIAJ 1/2026 → comprova que segurança adversarial é requisito de governança
- Nota Técnica CNJ (3 Teses) → estabelece parâmetros de supervisão humana significativa
- CIJMG 19/2026 → diferencia dolo de erro para enquadramento de conduta adversária

**Fluxo de impugnação:**

```
1. Decisão com suspeita de IA
   ↓
2. Verificar classificação de risco do sistema (AR4? BR4?)
   ↓
3. Exigir apresentação de:
   ├── AIA (art. 14) — se alto risco
   ├── Logs de operação (art. 13, V)
   ├── Relatórios de auditoria (art. 12, VIII)
   └── Registro de uso de IA (art. 19, §6º)
   ↓
4. Se não apresentar → violação da Res. 615
   ↓
5. Peticionar ao CNIAJ (art. 5º, §3º + 9º, §3º)
   ↓
6. Requerer auditoria + reclassificação de risco
```

### 🟨 Frente 2 — Prompt Injection

**Marco principal:** CNIAJ 1/2026 + Proseg-IA + 3 Teses

**Instrumentos de apoio:**
- Res. 615, arts. 2º, XI (segurança informação), 13, V (logs), 30 (vedação compartilhamento), 42 (eventos adversos)
- CIJMG 19/2026 → enquadramento como litigância de má-fé + fraude processual
- CPC 77, 80, 81 → sanções processuais
- CP 347 → fraude processual

**Cadeia normativa:**

```
Res. 615, art. 2º, XI (segurança informação)
  ↓ (fundamento)
CNIAJ 1/2026 (reconhecimento do risco)
  ↓ (programa)
Proseg-IA (7 medidas — ingestão segura, segregação, filtragem, etc.)
  ↓ (tese vinculante)
Nota Técnica CNJ (3 Teses — segurança adversarial = governança)
  ↓ (enquadramento penal)
CIJMG 19/2026 (dolo → fraude processual → CP 347 + CPC 80)
```

### 🟩 Frente 3 — Detecção IA em Decisões

**Marco principal:** Res. 615, arts. 19, §6º; 21, §2º; 33

**Instrumentos de apoio:**
- Res. 615, arts. 3º, II (contestabilidade), 3º, V (identidade física do juiz)
- Anexo AR4 (juízos conclusivos sobre aplicação da norma)
- Anexo BR4 (produção de textos de apoio)
- Pipeline forense implementado em `47-pipeline-forense-ia.py`

**Indicadores de detecção (cruzamento norma × evidência):**

| Evidência | Base Legal | Peso |
|:----------|:-----------|:----:|
| Decisão padronizada, sem individualização | Art. 3º, V (identidade física) | 🔴 Alto |
| Linguagem genérica, repetitiva | Art. 19, §6º (registro automático) | 🟡 Médio |
| Ausência de motivação específica | Art. 3º, II (contestabilidade) | 🔴 Alto |
| Parágrafos de tamanho uniforme | Art. 33 (informação ao usuário externo) | 🟡 Médio |
| Numeração artificial padronizada | Art. 21 (transparência no PJe) | 🟢 Baixo |

---

## 4. Cadência Regulatória (2025-2026)

```
Mar/2025 ─── Res. CNJ 615/2025 publicada
  ↓ (120 dias vacatio)
Jul/2025 ─── Res. 615 entra em vigor
  ↓ (prazo 12 meses)
Mar/2026 ─── Prazo de adequação de projetos existentes (art. 45)
  ↓
Mar/2026 ─── Res. CNJ 674/2026 (composição CNIAJ)
  ↓
Abr/2026 ─── IAJus 2026 — Sinapses 2.0
  ↓
Mai/2026 ─── CNIAJ 1/2026 + Proseg-IA
  ↓
Jun/2026 ─── Nota Técnica CNJ (3 Teses vinculantes)
  ↓
Jul/2026 ───🔴 NÓS ESTAMOS AQUI
  ↓
Mar/2027 ─── Primeira revisão anual da classificação de riscos (art. 11, §2º)
```

---

## 5. Conexões Transversais

### 5.1 Supervisão Humana — Conceito Transversal

Presente em:
- Res. 615: arts. 2º, V; 3º, VII; 19, §3º, II; 32; 34
- CNIAJ 1/2026: diretriz de supervisão humana significativa
- Proseg-IA: eixo de capacitação e revisão
- Tese 3: "supervisão humana significativa"

**📌 Tese consolidada:** A Res. 615 exige supervisão humana **efetiva, periódica e adequada** (art. 3º, VII) em **todas as etapas** (art. 2º, V). O Proseg-IA complementa com a exigência de que a supervisão seja **significativa** — não meramente formal.

### 5.2 Transparência — Conceito Transversal

Presente em:
- Res. 615: arts. 1º, §3º; 3º, II; 12, I e VIII; 22; 33
- CNIAJ 1/2026: diretriz de transparência
- Sinapses: arts. 23-25

### 5.3 Auditabilidade — Conceito Transversal

Presente em:
- Res. 615: arts. 4º, XVII (definição); 12; 14; 39-41
- Proseg-IA: eixo de auditoria
- Tese 3: logs auditáveis

---

## 6. Índice de Documentos do Repositório

| Código | Documento | Conexões |
|:------:|:----------|:---------|
| `10-19_NORMATIVO/10-res-615-2025.md` | Texto integral da Res. CNJ 615/2025 | Base de todas as análises |
| `10-19_NORMATIVO/11-classificacao-riscos.md` | Anexo AR/BR | Classificação de risco de cada sistema |
| `10-19_NORMATIVO/12-res-615-anotada.md` | Anotação artigo por artigo | Gatilhos de impugnação |
| `10-19_NORMATIVO/13-cniaj-proseg-ia.md` | CNIAJ 1/2026 + Proseg-IA | Segurança adversarial |
| `10-19_NORMATIVO/14-nota-tecnica-prompt-injection.md` | Nota Técnica + 3 Teses | Enquadramento legal do PI |
| `10-19_NORMATIVO/15-sinapses-catalogo.md` | Catálogo Sinapses | Mapeamento de sistemas |
| `10-19_NORMATIVO/16-mapa-conexoes.md` | **Este documento** | Integração normativa |
| `20-29_PESQUISA/20-deteccao-prompt-injection-completo.md` | Técnicas de detecção de PI | Frente 2 |
| `20-29_PESQUISA/30-guia-forense-detecao-ia-decisoes.md` | Guia forense de detecção IA | Frente 3 |
| `40-49_FERRAMENTAS/47-pipeline-forense-ia.py` | Pipeline de análise forense | Frente 3 |
