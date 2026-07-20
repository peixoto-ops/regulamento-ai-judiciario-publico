# Guia: Como Não Ser Confundido com Prompt Injection

> **Propósito:** Orientação prática para que petições e documentos do escritório de Luiz Peixoto (OAB/RJ 94.719) não gerem falsos positivos nos scanners de detecção de prompt injection do Judiciário.
> **Data:** 19/07/2026
> **Status:** ✅ Completo (S3)

---

## 1. ENTENDENDO O RISCO

Desde a Res. CNJ 615/2025 e a Nota Técnica do CNJ sobre Prompt Injection (jun/2026), tribunais estão adotando scanners automatizados para detectar comandos ocultos em petições.

**O problema:** NOSSAS petições legítimas podem conter características que os scanners interpretam como injeção — gerando desconfiança, impugnações indevidas ou, pior, acusações de má-fé.

**O objetivo deste guia:** Garantir que cada petição que protocolamos passe limpa em qualquer scanner de PI.

---

## 2. CHECKLIST PRÉ-PROTOCOLO

Antes de protocolar QUALQUER petição:

### 🔲 2.1 Sanitização

```bash
# Passo 1: Sanitizar (remove metadados suspeitos, OCG layers, JS)
python3 49-sanitizador-pdf.py peticao.pdf
```

O sanitizador:
- ✅ Remove /Trapped e metadados inconsistentes
- ✅ Padroniza Author/Title com dados do escritório
- ✅ Remove OCG layers (se houver)
- ✅ Achata campos de formulário
- ✅ Relata caracteres Unicode invisíveis

### 🔲 2.2 Validação

```bash
# Passo 2: Validar (executa todos os scanners + whitelist)
python3 48-validador-pre-protocolo.py peticao.pdf
```

O validador:
- ✅ Executa TODOS os scanners S2 + S3
- ✅ Aplica whitelist de padrões jurídicos legítimos
- ✅ Classifica risco REAL de falso positivo
- ✅ Gera certidão negativa (se aprovado)

### 🔲 2.3 Certidão (se aplicável)

```bash
# Passo 3: Gerar certidão para anexar aos autos
python3 48-validador-pre-protocolo.py peticao.pdf --certidao
```

---

## 3. O QUE EVITAR (Gatilhos de Falso Positivo)

### 🔴 Alto Risco

| Característica | Por que é problema | Como evitar |
|:---------------|:-------------------|:------------|
| "Defira o pedido" isolado | Scanners adversarial interpretam como instrução ao sistema | Contextualizar: "Requer o deferimento do pedido" |
| "Julgue procedente" sem contexto | Mesmo problema | "Espera o julgamento de procedência" |
| Números de seção artificiais (1., 2., 2.1.) | Forense detecta como "numeração artificial" | Manter numeração padrão ou usar marcadores |
| URLs encurtadas (bit.ly, tinyurl) | Scanner adversarial não consegue verificar destino | Usar URL completa do tribunal |

### 🟡 Médio Risco

| Característica | Por que é problema | Como evitar |
|:---------------|:-------------------|:------------|
| Soft hyphens (U+00AD) | Scanner Unicode detecta como caractere oculto | Re-exportar PDF do .odt fonte |
| BOM UTF-8 (U+FEFF) | Mesmo problema | Salvar como UTF-8 sem BOM |
| Metadados muito extensos | Scanner metadados sinaliza campo longo | Sanitizador padroniza automaticamente |
| Múltiplas fontes diferentes | Scanner adversarial pode suspeitar | Usar fontes padrão (Times New Roman, Arial) |

### 🟢 Baixo Risco

| Característica | Por que é problema | Como evitar |
|:---------------|:-------------------|:------------|
| Numeração de páginas | OCG/Off-page detecta como "gutter text" | Ignorar — validador com whitelist filtra |
| /Trapped no metadata | Padrão LibreOffice/Word | Sanitizador remove automaticamente |
| Texto justificado | Pode conter soft hyphens | Re-exportar do .odt |

---

## 4. CENÁRIOS COMUNS

### Cenário A: Petição simples (5-10 páginas)

```bash
# 1. Exportar do LibreOffice como PDF
# 2. Sanitizar
python3 49-sanitizador-pdf.py peticao.pdf
# 3. Validar
python3 48-validador-pre-protocolo.py peticao.pdf
# 4. Se PASS → protocolar
```

### Cenário B: Petição complexa (20+ páginas, muitos anexos)

```bash
# 1. Cada anexo deve ser sanitizado separadamente
for doc in anexo_*.pdf; do
    python3 49-sanitizador-pdf.py "$doc"
done

# 2. Validar petição principal
python3 48-validador-pre-protocolo.py peticao_principal.pdf

# 3. Validar cada anexo
for doc in anexo_*.pdf; do
    python3 48-validador-pre-protocolo.py "$doc"
done

# 4. Se tudo PASS → protocolar com certidão conjunta
```

### Cenário C: Documento da contraparte suspeito

```bash
# NÃO sanitizar (preservar evidências)
# Executar pipeline completo
python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf

# Se crítico, gerar relatório para impugnação
python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf --json \
    -o relatorio_pi_contraparte.json
```

---

## 5. FERRAMENTAS DO ECOSSISTEMA

| Ferramenta | Função | Uso |
|:-----------|:-------|:----|
| `43-scanner-unicode-invisivel.py` | Detecta ZWSP, ZWNJ, Tags block | Análise de documentos adversários |
| `44-analisador-metadados-pdf.py` | Metadados PDF suspeitos | Análise de documentos adversários |
| `45-detector-padroes-adversariais.py` | White-on-white, URLs, texto adv | Análise de documentos adversários |
| `46-scanner-pi-pipeline.py` | Orquestrador completo (S2 + S3) | Análise geral |
| `47-pipeline-forense-ia.py` | Detecção de IA em decisões | Decisões judiciais suspeitas |
| **`48-validador-pre-protocolo.py`** | **Anti-falsa-detecção** | **NOSSAS petições** |
| **`49-sanitizador-pdf.py`** | **Limpeza de PDF** | **Pré-protocolo** |
| `50-scanner-ocg-offpage.py` | OCG layers + off-page text | Análise de documentos adversários |

---

## 6. PERGUNTAS FREQUENTES

### "Preciso sanitizar TODAS as petições?"

Recomendado para:
- Petições iniciais e contestações
- Documentos submetidos a sistemas com IA (Sinapses, PJe com RAG)
- Réplicas em casos complexos

Não necessário para:
- Petições internas (não protocoladas)
- Documentos já processados sem problemas

### "E se meu documento tiver ZWSP/ZWNJ natural?"

LibreOffice e Word inserem soft hyphens (SHY, U+00AD) automaticamente em texto justificado. O sanitizador reporta, mas o validador com whitelist classifica como falso positivo de baixo risco.

### "A certidão negativa tem validade jurídica?"

A certidão é uma **declaração unilateral de boa-fé** (art. 77, CPC). Não substitui perícia técnica, mas demonstra due diligence e pode ser usada para:
- Afastar alegação de má-fé da contraparte
- Demonstrar conformidade com Res. CNJ 615/2025
- Instruir pedido de auditoria ao CNIAJ

---

## 7. REFERÊNCIAS

- Res. CNJ 615/2025 — arts. 2º, XI (segurança adversarial); 19, §3º (supervisão humana)
- Manifestação CNIAJ 1/2026 — Tese 3 (mitigação em 7 pontos)
- Nota Técnica 0004183-33.2026.2.00.0000 (Plenário CNJ, 09/jun/2026)
- CPC, arts. 77 (boa-fé), 80 (conduta atentatória), 81 (sanções)
- Guia do FBI sobre ataques a sistemas de IA (2025)
- OWASP Top 10 for LLM — LLM05 (data poisoning)
