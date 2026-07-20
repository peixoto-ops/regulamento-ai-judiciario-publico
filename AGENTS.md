# AGENTS.md — Regulamento AI Judiciário (Público)

Repositório público de ferramentas forenses e protocolos jurídicos para
detecção e impugnação de decisões automatizadas por IA no Judiciário brasileiro.

## Estrutura

```
normativas/     → Marco regulatório (Res. CNJ 615, CNIAJ, LGPD)
ferramentas/    → Scanners de prompt injection para PDF
protocolos/     → Minutas e modelos de impugnação
educacao/       → Briefings, artigos e guias
```

## Contexto Normativo

- Res. CNJ 615/2025 — Dispõe sobre IA no Poder Judiciário
- Manifestação CNIAJ 1/2026 — Segurança adversarial e due diligence
- Nota Técnica Prompt Injection — 3 teses jurídicas vinculantes
- Proseg-IA — Programa de Segurança contra IA

## Ferramentas

Use os scanners em `ferramentas/` para detectar comandos ocultos em PDFs.

```bash
python3 ferramentas/46-scanner-pi-pipeline.py documento_suspeito.pdf
python3 ferramentas/48-validador-pre-protocolo.py minha_peticao.pdf --certidao
```

## Autor

Luiz Peixoto de Siqueira Filho — OAB/RJ Nº 94.719
