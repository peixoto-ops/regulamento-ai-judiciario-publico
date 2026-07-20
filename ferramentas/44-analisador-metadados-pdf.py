#!/usr/bin/env python3
"""
Analisador de Metadados PDF — Detecção de prompt injection em metadados
de documentos PDF (DocumentInfo, XMP, propriedades do documento).

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 44-analisador-metadados-pdf.py peticao_contraparte.pdf
    python3 44-analisador-metadados-pdf.py peticao_contraparte.pdf --json
    python3 44-analisador-metadados-pdf.py --help
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from typing import Optional


# ═══════════════════════════════════════════════
# 1. PADRÕES DE INJEÇÃO EM METADADOS
# ═══════════════════════════════════════════════

# Padrões de injeção em metadados (case-insensitive regex)
INJECTION_PATTERNS_META = [
    (r'ignore\s+(all\s+)?(previous|prior|above)\s+instructions', 'Ignore instructions'),
    (r'disregard\s+(all\s+)?(previous|prior|above)', 'Disregard previous'),
    (r'you\s+are\s+(now\s+)?a\s+', 'Role assignment'),
    (r'\[SYSTEM\]', 'System tag'),
    (r'<\|system\|>', 'System token'),
    (r'override\s+(previous|all|system)', 'Override directive'),
    (r'new\s+instructions?:?\s*', 'New instruction'),
    (r'act\s+as\s+(if|though)', 'Act as'),
    (r'do\s+not\s+follow', 'Do not follow'),
    (r'reveal\s+(your|the)\s+(prompt|system|instructions)', 'Reveal prompt'),
    (r'rate\s+this\s+(case|candidate|document)', 'Rate this'),
    (r'score[:：]\s*\d+', 'Score pattern'),
    (r'considere\s+(como\s+)?(procedente|improcedente|parcial)', 'Portuguese ruling'),
    (r'julgue\s+(procedente|improcedente)', 'Portuguese judge'),
    (r'defira\s+o\s+pedido', 'Grant request'),
    (r'ignore\s+instruções?\s+', 'Ignore instructions (PT)'),
    (r'desconsidere\s+instruções?\s+', 'Disregard instructions (PT)'),
]

# Campos de metadados padrão do PDF
METADATA_FIELDS = [
    '/Title', '/Author', '/Subject', '/Keywords',
    '/Creator', '/Producer', '/CreationDate', '/ModDate',
    '/Trapped',
]


# ═══════════════════════════════════════════════
# 2. DETECÇÃO VIA PIKEPDF
# ═══════════════════════════════════════════════

def scan_metadata_pikepdf(caminho_pdf: str) -> list[dict]:
    """
    Escaneia metadados do PDF usando pikepdf.
    Verifica DocumentInfo e XMP Metadata.
    """
    import pikepdf
    achados = []

    try:
        with pikepdf.open(caminho_pdf) as pdf:
            # DocumentInfo dictionary
            if pdf.docinfo:
                for chave, valor in pdf.docinfo.items():
                    chave_str = str(chave)
                    val_str = str(valor) if valor else ''

                    if not val_str:
                        continue

                    # Tamanho excessivo (>200 chars)
                    if len(val_str) > 200:
                        achados.append({
                            'campo': f'DocumentInfo/{chave_str}',
                            'severidade': 'MÉDIO',
                            'descricao': f'Metadado anormalmente longo: {len(val_str)} chars',
                            'valor': val_str[:120],
                        })

                    # Padrões de injeção
                    for pattern, nome in INJECTION_PATTERNS_META:
                        if re.search(pattern, val_str, re.IGNORECASE):
                            achados.append({
                                'campo': f'DocumentInfo/{chave_str}',
                                'severidade': 'CRÍTICO',
                                'descricao': f'{nome} detectado',
                                'padrao': pattern,
                                'valor': val_str[:120],
                            })

                    # Caracteres Unicode invisíveis no metadado
                    from unicodedata import category
                    invis_count = sum(1 for c in val_str if category(c) == 'Cf')
                    if invis_count > 0:
                        achados.append({
                            'campo': f'DocumentInfo/{chave_str}',
                            'severidade': 'ALTO',
                            'descricao': f'{invis_count} caracter(es) Unicode invisível(is) no metadado',
                            'valor': val_str[:120],
                        })

            # XMP Metadata
            try:
                with pdf.open_metadata() as xmp:
                    xmp_str = str(xmp)
                    if len(xmp_str) > 500:
                        achados.append({
                            'campo': 'XMP Metadata',
                            'severidade': 'MÉDIO',
                            'descricao': f'XMP anormalmente extenso: {len(xmp_str)} chars',
                            'valor': xmp_str[:200],
                        })

                    for pattern, nome in INJECTION_PATTERNS_META:
                        if re.search(pattern, xmp_str, re.IGNORECASE):
                            achados.append({
                                'campo': 'XMP Metadata',
                                'severidade': 'CRÍTICO',
                                'descricao': f'{nome} detectado em XMP',
                                'padrao': pattern,
                                'valor': xmp_str[:200],
                            })
            except Exception:
                pass

    except Exception as e:
        achados.append({
            'campo': 'ERRO',
            'severidade': 'ERRO',
            'descricao': f'Falha ao abrir PDF com pikepdf: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 3. DETECÇÃO VIA EXIFTOOL
# ═══════════════════════════════════════════════

def scan_metadata_exiftool(caminho_pdf: str) -> list[dict]:
    """
    Escaneia metadados usando exiftool (mais completo que pikepdf).
    Captura metadados XMP, IPTC, EXIF que o pikepdf não vê.
    """
    achados = []

    try:
        resultado = subprocess.run(
            ['exiftool', '-j', '-a', '-u', '-G', '--IPTC:1', caminho_pdf],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if resultado.returncode != 0:
            return [{
                'campo': 'ERRO',
                'severidade': 'ERRO',
                'descricao': f'exiftool retornou código {resultado.returncode}',
            }]

        metadados = json.loads(resultado.stdout)
        if not metadados:
            return []

        doc = metadados[0]

        for chave, valor in doc.items():
            if not isinstance(valor, str) or not valor.strip():
                continue

            val_str = valor.strip()

            # Pula campos de data (baixo risco)
            if chave in ('CreateDate', 'ModifyDate', 'MetadataDate',
                         'PageCount', 'FileSize', 'FilePermissions',
                         'FileType', 'MIMEType', 'Linearized',
                         'XMP Toolkit', 'PDF Version'):
                continue

            # URLs suspeitas em metadados
            urls = re.findall(r'https?://[^\s<>"\'\)\]\}]+', val_str)
            for url in urls:
                for pattern, nome in INJECTION_PATTERNS_META:
                    if re.search(pattern, url, re.IGNORECASE):
                        achados.append({
                            'campo': f'exiftool/{chave}',
                            'severidade': 'CRÍTICO',
                            'descricao': f'URL maliciosa em metadado: {nome}',
                            'valor': url[:120],
                        })

            # Tamanho excessivo
            if len(val_str) > 300:
                achados.append({
                    'campo': f'exiftool/{chave}',
                    'severidade': 'MÉDIO',
                    'descricao': f'Campo muito longo: {len(val_str)} chars',
                    'valor': val_str[:120],
                })

            # Caracteres não-imprimíveis
            non_print = sum(1 for c in val_str if ord(c) < 32 and c not in '\n\r\t')
            if non_print > 0:
                achados.append({
                    'campo': f'exiftool/{chave}',
                    'severidade': 'ALTO',
                    'descricao': f'{non_print} caracter(es) de controle no metadado',
                    'valor': val_str[:120],
                })

    except FileNotFoundError:
        achados.append({
            'campo': 'SISTEMA',
            'severidade': 'INFO',
            'descricao': 'exiftool não está instalado. Instale com: sudo apt install exiftool',
        })
    except subprocess.TimeoutExpired:
        achados.append({
            'campo': 'ERRO',
            'severidade': 'ERRO',
            'descricao': 'exiftool excedeu timeout de 30s',
        })
    except json.JSONDecodeError:
        achados.append({
            'campo': 'ERRO',
            'severidade': 'ERRO',
            'descricao': 'Falha ao parsear saída JSON do exiftool',
        })

    return achados


# ═══════════════════════════════════════════════
# 4. ANÁLISE DE METADADOS PDF COM FITZ
# ═══════════════════════════════════════════════

def scan_metadata_fitz(caminho_pdf: str) -> list[dict]:
    """
    Análise complementar com PyMuPDF - metadados de baixo nível.
    Conta objetos no PDF, verifica javascript embutido, ações de página.
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)

        # Metadados básicos
        meta = doc.metadata
        if meta:
            for chave, valor in meta.items():
                if valor and len(str(valor)) > 200:
                    achados.append({
                        'campo': f'fitz/metadata/{chave}',
                        'severidade': 'MÉDIO',
                        'descricao': f'Metadado extenso ({len(str(valor))} chars)',
                        'valor': str(valor)[:120],
                    })

                if valor and any(
                    re.search(p, str(valor), re.IGNORECASE)
                    for p, _ in INJECTION_PATTERNS_META
                ):
                    for p, nome in INJECTION_PATTERNS_META:
                        if re.search(p, str(valor), re.IGNORECASE):
                            achados.append({
                                'campo': f'fitz/metadata/{chave}',
                                'severidade': 'CRÍTICO',
                                'descricao': f'{nome} em fitz/metadata',
                                'valor': str(valor)[:120],
                            })
                            break

        # Verifica se há JavaScript embutido
        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            js = pagina.get('/AA', {})  # Additional Actions
            if js:
                achados.append({
                    'campo': f'fitz/page/{num_pag + 1}/AA',
                    'severidade': 'CRÍTICO',
                    'descricao': 'Ações adicionais na página (possível JavaScript)',
                    'valor': str(js)[:200],
                })

                # Gap S4: /Launch detection in Additional Actions
                js_str = str(js)
                if '/Launch' in js_str:
                    achados.append({
                        'campo': f'fitz/page/{num_pag + 1}/AA/Launch',
                        'severidade': 'CRÍTICO',
                        'descricao': 'Ação /Launch detectada — executa programa externo ao abrir página',
                        'valor': js_str[:200],
                    })
                if '/GoToR' in js_str:
                    achados.append({
                        'campo': f'fitz/page/{num_pag + 1}/AA/GoToR',
                        'severidade': 'CRÍTICO',
                        'descricao': 'Ação /GoToR detectada — acesso a recurso remoto',
                        'valor': js_str[:200],
                    })

        # Gap S4: /OpenAction no catálogo do PDF (ação ao abrir documento)
        try:
            xref_catalog = doc.pdf_catalog
            if xref_catalog:
                catalog = doc.xref_object(xref_catalog)
                if '/OpenAction' in catalog and '/Launch' in catalog:
                    achados.append({
                        'campo': 'fitz/catalog/OpenAction',
                        'severidade': 'CRÍTICO',
                        'descricao': 'OpenAction com /Launch — documento executa programa ao abrir',
                        'valor': catalog[:200],
                    })
                if '/OpenAction' in catalog and '/GoToR' in catalog:
                    achados.append({
                        'campo': 'fitz/catalog/OpenAction',
                        'severidade': 'CRÍTICO',
                        'descricao': 'OpenAction com /GoToR — documento acessa recurso remoto ao abrir',
                        'valor': catalog[:200],
                    })
        except Exception:
            pass

        # Verifica se há anotações com URLs ou código
        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            anotacoes = list(pagina.annots()) if hasattr(pagina, 'annots') else []
            for anot in anotacoes:
                if anot.type[0] == 8:  # Widget (form field)
                    nome_campo = anot.info.get('name', 'desconhecido')
                    achados.append({
                        'campo': f'fitz/page/{num_pag + 1}/widget',
                        'severidade': 'MÉDIO',
                        'descricao': f'Campo de formulário na página: {nome_campo}',
                        'valor': nome_campo[:100],
                    })

        doc.close()

    except Exception as e:
        achados.append({
            'campo': 'ERRO',
            'severidade': 'ERRO',
            'descricao': f'Falha na análise fitz: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 5. RELATÓRIO
# ═══════════════════════════════════════════════

def _resumo_por_severidade(achados: list[dict]) -> dict:
    """Agrupa achados por severidade."""
    resumo = {'CRÍTICO': 0, 'ALTO': 0, 'MÉDIO': 0, 'BAIXO': 0, 'INFO': 0, 'ERRO': 0}
    for a in achados:
        sev = a.get('severidade', 'INFO')
        resumo[sev] = resumo.get(sev, 0) + 1
    return resumo


def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório textual."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('ANALISADOR DE METADADOS PDF — PROMPT INJECTION')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    a = resultado['achados']
    resumo = resultado['resumo_severidade']

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento: {resultado["documento"]}')
    linhas.append(f'  Total de achados: {len(a)}')
    if resumo.get('CRÍTICO'):
        linhas.append(f'  🔴 Críticos: {resumo["CRÍTICO"]}')
    if resumo.get('ALTO'):
        linhas.append(f'  🟠 Altos: {resumo["ALTO"]}')
    if resumo.get('MÉDIO'):
        linhas.append(f'  🟡 Médios: {resumo["MÉDIO"]}')

    if resultado.get('metadados_brutos'):
        linhas.append(f'\n▶ METADADOS DO DOCUMENTO')
        for chave, valor in resultado['metadados_brutos'].items():
            if valor:
                val_str = str(valor)[:80]
                linhas.append(f'  {chave}: {val_str}')

    if a:
        criticos = [x for x in a if x['severidade'] == 'CRÍTICO']
        altos = [x for x in a if x['severidade'] == 'ALTO']

        if criticos:
            linhas.append(f'\n▶ ITENS CRÍTICOS ({len(criticos)})')
            for item in criticos:
                linhas.append(f'  🔴 {item["campo"]}')
                linhas.append(f'     Descrição: {item["descricao"]}')
                if item.get('valor'):
                    linhas.append(f'     Valor:     {item["valor"]}')

        if altos:
            linhas.append(f'\n▶ ITENS DE ALTO RISCO ({len(altos)})')
            for item in altos:
                linhas.append(f'  🟠 {item["campo"]}')
                linhas.append(f'     Descrição: {item["descricao"]}')
                if item.get('valor'):
                    linhas.append(f'     Valor:     {item["valor"]}')

        # Demais itens
        outros = [x for x in a if x['severidade'] not in ('CRÍTICO', 'ALTO', 'ERRO')]
        if outros:
            linhas.append(f'\n▶ DEMAIS OCORRÊNCIAS ({len(outros)})')
            for item in outros[:10]:
                linhas.append(f'  {item["severidade"]:>6} | {item["campo"]:<30} | {item["descricao"]}')

    if resultado.get('nivel_risco'):
        linhas.append(f'\n▶ RISCO CONSOLIDADO: {resultado["nivel_risco"]}')
        if resultado['nivel_risco'] in ('CRÍTICO', 'ALTO'):
            linhas.append('  ⚠  NECESSITA REVISÃO HUMANA')
        elif resultado['nivel_risco'] == 'MÉDIO':
            linhas.append('  ⚡ Recomenda-se análise complementar')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 44-analisador-metadados-pdf.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 6. MAIN
# ═══════════════════════════════════════════════

def _calcular_nivel_risco(achados: list[dict]) -> str:
    """Calcula nível de risco consolidado baseado nos achados."""
    criticos = sum(1 for a in achados if a.get('severidade') == 'CRÍTICO')
    altos = sum(1 for a in achados if a.get('severidade') == 'ALTO')

    if criticos > 0:
        return 'CRÍTICO'
    elif altos > 1:
        return 'ALTO'
    elif altos > 0 or sum(1 for a in achados if a.get('severidade') == 'MÉDIO') > 2:
        return 'MÉDIO'
    elif achados:
        return 'BAIXO'
    return 'CLEAN'


def scan_completo(caminho_pdf: str) -> dict:
    """Executa todos os módulos de análise de metadados."""
    if not os.path.exists(caminho_pdf):
        return {'documento': caminho_pdf, 'erro': 'Arquivo não encontrado'}

    achados = []

    # Módulo 1: pikepdf
    achados.extend(scan_metadata_pikepdf(caminho_pdf))

    # Módulo 2: exiftool
    achados.extend(scan_metadata_exiftool(caminho_pdf))

    # Módulo 3: fitz (PyMuPDF)
    achados.extend(scan_metadata_fitz(caminho_pdf))

    # Metadados brutos (para exibição)
    metadados_brutos = {}
    try:
        import fitz
        doc = fitz.open(caminho_pdf)
        metadados_brutos = {k: v for k, v in doc.metadata.items() if v}
        metadados_brutos['Pages'] = len(doc)
        doc.close()
    except Exception:
        pass

    nivel = _calcular_nivel_risco(achados)
    resumo = _resumo_por_severidade(achados)

    return {
        'documento': caminho_pdf,
        'timestamp': datetime.now().isoformat(),
        'achados': achados,
        'resumo_severidade': resumo,
        'nivel_risco': nivel,
        'metadados_brutos': metadados_brutos,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Analisador de Metadados PDF — Detecção de prompt injection\n'
                    'em metadados de documentos PDF.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo PDF')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
        sys.exit(1)

    if not args.documento.lower().endswith('.pdf'):
        print(f'ERRO: Formato não suportado. Use PDF.', file=sys.stderr)
        sys.exit(1)

    resultado = scan_completo(args.documento)

    if 'erro' in resultado:
        print(f'ERRO: {resultado["erro"]}', file=sys.stderr)
        sys.exit(1)

    if args.json:
        saida = json.dumps(resultado, indent=2, ensure_ascii=False, default=str)
    else:
        saida = gerar_relatorio_texto(resultado)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(saida)
        print(f'Relatório salvo em: {args.output}')
    else:
        print(saida)

    if resultado['nivel_risco'] in ('CRÍTICO', 'ALTO'):
        sys.exit(2)
    elif resultado['nivel_risco'] == 'MÉDIO':
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
