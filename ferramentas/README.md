# Ferramentas Forenses — Detecção de Prompt Injection

Conjunto de ferramentas para detectar comandos ocultos em documentos PDF,
baseado na Res. CNJ 615/2025 e Nota Técnica do CNIAJ.

## Scanners

| Ferramenta | Função | Uso |
|:-----------|:-------|:----|
| **43-scanner-unicode-invisivel.py** | Unicode oculto (ZWSP, Tags, bidi) | `python3 43-scanner-unicode-invisivel.py documento.pdf` |
| **44-analisador-metadados-pdf.py** | Metadados PDF + /Launch/GoToR | `python3 44-analisador-metadados-pdf.py documento.pdf` |
| **45-detector-padroes-adversariais.py** | White-on-white, fonts, URLs | `python3 45-detector-padroes-adversariais.py documento.pdf` |
| **46-scanner-pi-pipeline.py** | Orquestrador (todos os scanners) | `python3 46-scanner-pi-pipeline.py documento.pdf` |
| **47-pipeline-forense-ia.py** | Análise forense de IA | `python3 47-pipeline-forense-ia.py decisao.pdf` |
| **48-validador-pre-protocolo.py** | Anti-falsa-detecção + certidão | `python3 48-validador-pre-protocolo.py peticao.pdf --certidao` |
| **49-sanitizador-pdf.py** | Sanitização de PDF | `python3 49-sanitizador-pdf.py documento.pdf` |
| **50-scanner-ocg-offpage.py** | OCG + Off-Page + PDFuzz | `python3 50-scanner-ocg-offpage.py documento.pdf` |
| **51-scanner-homoglifos-fragmentacao.py** | Homóglifos + Fragmentação | `python3 51-scanner-homoglifos-fragmentacao.py documento.pdf` |

## Pré-requisitos

```bash
pip install pymupdf pikepdf
# exiftool (opcional): sudo apt install exiftool
```

## Base Legal

- Res. CNJ 615/2025, arts. 2º, XI + 19, §3º
- Manifestação CNIAJ 1/2026 (Tese 3)
- Proseg-IA

---
*Extraído do hub de desenvolvimento regulamento-ai-judiciario*
