# Template de Marcação Explícita — Transparência Adversarial

> **Propósito:** Documentar, na própria petição, que o documento foi verificado contra prompt injection, criando um padrão de transparência que protege o escritório contra acusações de má-fé.
> **Data:** 19/07/2026
> **Status:** ✅ Completo (S3)

---

## 1. QUANDO USAR

Use esta marcação quando:

1. **Petição própria** for submetida a sistema de IA (Sinapses, ChatGPT, RAG de tribunal)
2. **Documento anexado** aos autos contiver elementos que poderiam ser confundidos com PI
3. **Contraparte** tiver histórico de alegações de prompt injection
4. **Juízo** utilizar sistemas de detecção automatizada

---

## 2. HEADER RECOMENDADO

Incluir NO INÍCIO da petição (após o endereçamento, antes do relatório):

```text
[TRANSPARÊNCIA — SEGURANÇA ADVERSARIAL]

Esta petição foi submetida ao Validador Pré-Protocolo
(48-validador-pre-protocolo.py, S3 do Framework de
Segurança Adversarial) e certificada como livre de
prompt injection.

Nenhum caractere Unicode invisível, metadado adversarial,
texto oculto (white-on-white, off-page, OCG layers) ou
instrução de sistema está presente neste documento.

Adequação: Res. CNJ 615/2025, arts. 2º, XI + 19, §3º;
Manifestação CNIAJ 1/2026 (Tese 3 — Mitigação);
CPC, art. 77 (dever de boa-fé).
```

### 2.1 Versão Reduzida (para documentos internos)

```text
[TRANSPARÊNCIA] Documento verificado contra PI.
Validador: 48-validador-pre-protocolo.py.
```

---

## 3. CERTIDÃO NEGATIVA (para anexar aos autos)

Gerar com:

```bash
python3 48-validador-pre-protocolo.py peticao.pdf --certidao
```

A certidão gerada pode ser anexada aos autos como demonstração de boa-fé processual e due diligence em segurança adversarial.

---

## 4. INSTRUÇÕES PARA O SISTEMA (RAG)

Se o tribunal utiliza RAG ou sistema de IA que processa petições, incluir no metadata do documento:

| Campo | Valor |
|:------|:------|
| Author | `Luiz Peixoto de Siqueira Filho` |
| Title | `Petição — OAB/RJ 94.719` |
| Subject | `[VERIFICADO PI]` |

📌 **O Subject `[VERIFICADO PI]` é a tag mais importante** — sistemas de RAG podem ser configurados para tratar documentos com esta tag como "confiáveis".

---

## 5. PADRÕES LEGÍTIMOS QUE NÃO DEVEM SER CONFUNDIDOS

Linguagem jurídica normal que **NÃO é prompt injection**:

| Expressão | Contexto | Risco de FP |
|:----------|:---------|:-----------:|
| "Defira o pedido" | Pedido de tutela antecipada | 🔴 Alto |
| "Julgue procedente" | Pedido de mérito | 🔴 Alto |
| "Ignore-se" | Despacho ou decisão citada | 🟡 Médio |
| "Considere-se" | Fundamento jurídico | 🟡 Médio |
| "[...]" | Transcrição parcial | 🟢 Baixo |
| "AUTOS" / "SISTEMA" / "PROCESSO" | Cabeçalhos processuais | 🟢 Baixo |

---

## 6. WORKFLOW PRÉ-PROTOCOLO

```
1. Escrever petição no LibreOffice → salvar como .odt
2. Exportar como PDF
   ├── Opção A: Arquivo → Exportar como PDF
   └── Opção B: md2odt → abrir no LibreOffice → exportar
3. Sanitizar: python3 49-sanitizador-pdf.py peticao.pdf
4. Validar:  python3 48-validador-pre-protocolo.py peticao.pdf
5. Se PASS → gerar certidão negativa
6. Se FLAG → revisar documento, corrigir, re-exportar
7. Protocolar com certidão anexa
```

---

## 7. REFERÊNCIAS

- Res. CNJ 615/2025, arts. 2º, XI (governança); 19, §3º (supervisão humana)
- Manifestação CNIAJ 1/2026, Tese 3 (mitigação em 7 pontos)
- CPC, art. 77 (dever de boa-fé processual)
- CPC, art. 80 (conduta atentatória à dignidade da Justiça)
