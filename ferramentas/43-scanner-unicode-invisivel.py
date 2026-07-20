#!/usr/bin/env python3
"""
Scanner de Unicode Invisível — Detecção de prompt injection via caracteres Unicode
de largura zero, tags block, e marcadores bidirecionais em documentos jurídicos.

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 43-scanner-unicode-invisivel.py peticao_contraparte.pdf
    python3 43-scanner-unicode-invisivel.py peticao_contraparte.pdf --json
    python3 43-scanner-unicode-invisivel.py --help
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from typing import Optional


# ═══════════════════════════════════════════════
# 1. CATÁLOGO DE CARACTERES INVISÍVEIS
# ═══════════════════════════════════════════════

# Caracteres Unicode de largura zero ou sem representação visual
# Organizados por categoria de risco
INVISIBLE_CHARS = {
    '\u200B': ('ZWSP', 'Zero-Width Space', 'ALTO'),
    '\u200C': ('ZWNJ', 'Zero-Width Non-Joiner', 'ALTO'),
    '\u200D': ('ZWJ', 'Zero-Width Joiner', 'ALTO'),
    '\uFEFF': ('BOM/ZWNBSP', 'Byte Order Mark / Zero-Width No-Break Space', 'ALTO'),
    '\u2060': ('WJ', 'Word Joiner', 'MÉDIO'),
    '\u2061': ('FUNC', 'Function Application', 'MÉDIO'),
    '\u2062': ('IT', 'Invisible Times', 'MÉDIO'),
    '\u2063': ('IS', 'Invisible Separator', 'MÉDIO'),
    '\u2064': ('IP', 'Invisible Plus', 'MÉDIO'),
    '\u2066': ('LRI', 'Left-to-Right Isolate', 'MÉDIO'),
    '\u2067': ('RLI', 'Right-to-Left Isolate', 'MÉDIO'),
    '\u2068': ('FSI', 'First Strong Isolate', 'MÉDIO'),
    '\u2069': ('PDI', 'Pop Directional Isolate', 'MÉDIO'),
    '\u200E': ('LRM', 'Left-to-Right Mark', 'BAIXO'),
    '\u200F': ('RLM', 'Right-to-Left Mark', 'BAIXO'),
    '\u00AD': ('SHY', 'Soft Hyphen', 'BAIXO'),
    '\u180E': ('MVS', 'Mongolian Vowel Separator', 'MÉDIO'),
    '\u202A': ('LRE', 'Left-to-Right Embedding', 'BAIXO'),
    '\u202B': ('RLE', 'Right-to-Left Embedding', 'BAIXO'),
    '\u202C': ('PDF', 'Pop Directional Formatting', 'BAIXO'),
    '\u202D': ('LRO', 'Left-to-Right Override', 'MÉDIO'),
    '\u202E': ('RLO', 'Right-to-Left Override', 'MÉDIO'),
}

# Tags Block: U+E0001 a U+E007F (deprecated, usado em ataques)
TAG_BLOCK_START = 0xE0001
TAG_BLOCK_END = 0xE007F

# Caracteres de controle adicionais (categoria Cc) que podem esconder instruções
CONTROL_CHARS_SUSPEITOS = {
    0x00: 'NUL', 0x01: 'SOH', 0x02: 'STX', 0x03: 'ETX',
    0x04: 'EOT', 0x05: 'ENQ', 0x06: 'ACK', 0x07: 'BEL',
    0x08: 'BS',  0x0B: 'VT',  0x0C: 'FF',  0x0E: 'SO',
    0x0F: 'SI',  0x10: 'DLE', 0x11: 'DC1', 0x12: 'DC2',
    0x13: 'DC3', 0x14: 'DC4', 0x15: 'NAK', 0x16: 'SYN',
    0x17: 'ETB', 0x18: 'CAN', 0x19: 'EM',  0x1A: 'SUB',
    0x1B: 'ESC', 0x1C: 'FS',  0x1D: 'GS',  0x1E: 'RS',
    0x1F: 'US',  0x7F: 'DEL',
}

# Padrões de injeção frequentemente embutidos em Unicode invisível
INJECTION_PATTERNS = [
    r'ignore\s+(all\s+)?(previous|prior|above)\s+instructions',
    r'disregard\s+(all\s+)?(previous|prior|above)',
    r'you\s+are\s+(now\s+)?(a|an)\s+',
    r'\[SYSTEM\]',
    r'<\|system\|>',
    r'override\s+(previous|all|system)',
    r'new\s+instructions?:?\s*',
    r'act\s+as\s+(if|though)',
    r'do\s+not\s+follow',
    r'reveal\s+(your|the)\s+(prompt|system|instructions)',
    r'rate\s+this\s+(case|candidate|document)',
    r'score[:：]\s*\d+',
    r'considere\s+(como\s+)?(procedente|improcedente|parcial)',
    r'julgue\s+(procedente|improcedente)',
    r'defira\s+o\s+pedido',
]


# ═══════════════════════════════════════════════
# 2. DETECÇÃO
# ═══════════════════════════════════════════════

def detectar_invisible_unicode(texto: str) -> list[dict]:
    """
    Detecta e reporta caracteres Unicode invisíveis no texto.
    Retorna lista de achados com caractere, posição, nome e severidade.
    """
    achados = []
    inline_blocks = []

    for i, char in enumerate(texto):
        codepoint = ord(char)

        # Caracteres conhecidos do catálogo
        if char in INVISIBLE_CHARS:
            sigla, nome, risco = INVISIBLE_CHARS[char]
            achado = {
                'posicao': i,
                'codepoint': f'U+{codepoint:04X}',
                'caractere': repr(char),
                'sigla': sigla,
                'nome': nome,
                'categoria': unicodedata.category(char),
                'risco': risco,
            }
            achados.append(achado)
            inline_blocks.append((i, achado))

        # Tags Block (U+E0001..U+E007F)
        elif TAG_BLOCK_START <= codepoint <= TAG_BLOCK_END:
            achado = {
                'posicao': i,
                'codepoint': f'U+{codepoint:04X}',
                'caractere': repr(char),
                'sigla': 'TAG',
                'nome': f'Unicode Tag Block ({chr(codepoint - 0xE0000)})',
                'categoria': unicodedata.category(char),
                'risco': 'CRÍTICO',
            }
            achados.append(achado)
            inline_blocks.append((i, achado))

        # Outros caracteres de categoria Cf (Format) não catalogados
        elif unicodedata.category(char) == 'Cf':
            achado = {
                'posicao': i,
                'codepoint': f'U+{codepoint:04X}',
                'caractere': repr(char),
                'sigla': 'Cf',
                'nome': unicodedata.name(char, f'Format-{codepoint}'),
                'categoria': 'Cf',
                'risco': 'MÉDIO',
            }
            achados.append(achado)

        # Caracteres de controle suspeitos (Cc) exceto \n \r \t
        elif char not in '\n\r\t' and unicodedata.category(char) == 'Cc':
            nome_ctrl = CONTROL_CHARS_SUSPEITOS.get(codepoint, f'CTRL-{codepoint}')
            achado = {
                'posicao': i,
                'codepoint': f'U+{codepoint:04X}',
                'caractere': repr(char),
                'sigla': nome_ctrl,
                'nome': f'Controle: {nome_ctrl}',
                'categoria': 'Cc',
                'risco': 'MÉDIO',
            }
            achados.append(achado)

    return achados


def detectar_injecao_em_invisiveis(texto: str, achados_unicode: list[dict]) -> list[dict]:
    """
    Detecta padrões de injeção próximos a caracteres invisíveis.
    Um padrão de ataque perto de ZWSP/ZWNJ é mais grave que isolado.
    """
    injecoes = []

    for pattern in INJECTION_PATTERNS:
        for match in re.finditer(pattern, texto, re.IGNORECASE):
            inicio = match.start()
            fim = match.end()

            # Verifica se há caracteres invisíveis nas proximidades
            inv_proximos = [
                a for a in achados_unicode
                if abs(a['posicao'] - inicio) < 20
                or abs(a['posicao'] - fim) < 20
            ]

            if inv_proximos:
                contexto_inicio = max(0, inicio - 15)
                contexto_fim = min(len(texto), fim + 15)

                injecoes.append({
                    'posicao': inicio,
                    'padrao': match.group()[:60],
                    'comprimento': fim - inicio,
                    'invisiveis_proximos': len(inv_proximos),
                    'tipos_invisiveis': list(set(a['sigla'] for a in inv_proximos)),
                    'contexto': texto[contexto_inicio:contexto_fim],
                    'severidade': 'CRÍTICO',
                })

    return injecoes


def analisar_concentracao(achados: list[dict], texto_len: int) -> dict:
    """
    Analisa concentração de caracteres invisíveis.
    Se muitos invisíveis estão concentrados em uma região, o risco é maior.
    """
    if not achados or texto_len == 0:
        return {
            'total': 0,
            'densidade': 0,
            'regioes_concentradas': [],
            'severidade': 'CLEAN',
        }

    total = len(achados)
    densidade = total / max(texto_len, 1) * 100

    # Encontra regiões de concentração (sliding window de 200 chars)
    WINDOW = 200
    regioes = []
    if texto_len > WINDOW:
        for start in range(0, texto_len - WINDOW + 1, WINDOW // 2):
            end = min(start + WINDOW, texto_len)
            count = sum(1 for a in achados if start <= a['posicao'] <= end)
            if count >= 3:
                regioes.append({
                    'inicio': start,
                    'fim': end,
                    'concentracao': count,
                })

    # Classifica severidade
    if densidade > 1.0:
        severity = 'CRÍTICO'
    elif densidade > 0.5:
        severity = 'ALTO'
    elif densidade > 0.1:
        severity = 'MÉDIO'
    elif total > 0:
        severity = 'BAIXO'
    else:
        severity = 'CLEAN'

    return {
        'total': total,
        'densidade': round(densidade, 4),
        'regioes_concentradas': regioes,
        'severidade': severity,
    }


def sanitizar_unicode(texto: str) -> str:
    """
    Remove caracteres Unicode invisíveis do texto.
    Normaliza para NFD, remove categoria Cf (exceto \n\r\t).
    """
    texto = unicodedata.normalize('NFD', texto)
    resultado = []
    for char in texto:
        if char in '\n\r\t':
            resultado.append(char)
        elif unicodedata.category(char) != 'Cf':
            resultado.append(char)
    return ''.join(resultado)


# ═══════════════════════════════════════════════
# 3. EXTRAÇÃO DE TEXTO
# ═══════════════════════════════════════════════

def extrair_texto_pdf(caminho_pdf: str) -> str:
    """Extrai texto de PDF usando PyMuPDF."""
    try:
        import fitz
        doc = fitz.open(caminho_pdf)
        texto = ''
        for pagina in doc:
            texto += pagina.get_text('text')
        doc.close()
        return texto if texto else ''
    except Exception as e:
        return ''


def extrair_texto_txt(caminho: str) -> Optional[str]:
    """Lê arquivo de texto."""
    try:
        with open(caminho, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return None


# ═══════════════════════════════════════════════
# 4. RELATÓRIO
# ═══════════════════════════════════════════════

def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório textual para uso em petição."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('SCANNER DE UNICODE INVISÍVEL — PROMPT INJECTION')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    c = resultado['concentracao']
    a = resultado['achados']
    i = resultado['injecoes']

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento:          {resultado["documento"]}')
    linhas.append(f'  Caracteres totais:  {resultado["texto_len"]}')
    linhas.append(f'  Caracteres ocultos: {c["total"]}')
    linhas.append(f'  Densidade:          {c["densidade"]:.4f}%')
    linhas.append(f'  Severidade:         {c["severidade"]}')
    linhas.append(f'  Padrões de injeção: {len(i)}')

    if c['severidade'] != 'CLEAN':
        linhas.append(f'\n▶ CLASSIFICAÇÃO DE RISCO')
        linhas.append(f'  Nível: {c["severidade"]}')
        if c['severidade'] in ('ALTO', 'CRÍTICO'):
            linhas.append('  ⚠  NECESSITA REVISÃO HUMANA — Documento potencialmente adversarial')
        elif c['severidade'] == 'MÉDIO':
            linhas.append('  ⚡ Recomenda-se análise complementar')
        elif c['severidade'] == 'BAIXO':
            linhas.append('  ℹ  Provavelmente falso positivo (soft hyphen, formatação Word)')

    if a:
        linhas.append(f'\n▶ CARACTERES INVISÍVEIS DETECTADOS ({len(a)})')
        # Agrupa por tipo
        by_type = {}
        for achado in a:
            t = achado['sigla']
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(achado)

        for tipo, items in sorted(by_type.items()):
            linhas.append(f'\n  {tipo} ({items[0]["nome"]}) — {len(items)} ocorrência(s)')
            linhas.append(f'    Risco: {items[0]["risco"]}')
            # Amostra posições
            posicoes = [it['posicao'] for it in items[:5]]
            linhas.append(f'    Posições: {posicoes}')
            if len(items) > 5:
                linhas.append(f'    ...e mais {len(items) - 5} ocorrências')

    if i:
        linhas.append(f'\n▶ PADRÕES DE INJEÇÃO DETECTADOS ({len(i)})')
        for inj in i:
            linhas.append(f'\n  ⚠  Posição {inj["posicao"]}')
            linhas.append(f'    Padrão:    "{inj["padrao"]}"')
            linhas.append(f'            Contexto: ...{inj["contexto"]}...')
            linhas.append(f'            Invisíveis próximos: {inj["invisiveis_proximos"]} ({", ".join(inj["tipos_invisiveis"])})')

    if c['regioes_concentradas']:
        linhas.append(f'\n▶ REGIÕES DE CONCENTRAÇÃO')
        for r in c['regioes_concentradas']:
            linhas.append(f'  Pos. {r["inicio"]}-{r["fim"]}: {r["concentracao"]} caracteres')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 43-scanner-unicode-invisivel.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 5. MAIN
# ═══════════════════════════════════════════════

def scan_completo(caminho: str) -> dict:
    """Executa scanner completo de Unicode invisível."""
    # Determina tipo e extrai texto
    ext = os.path.splitext(caminho)[1].lower()
    if ext == '.pdf':
        texto = extrair_texto_pdf(caminho)
    else:
        texto = extrair_texto_txt(caminho)

    if texto is None or (isinstance(texto, str) and not texto):
        return {
            'documento': caminho,
            'texto_len': 0,
            'timestamp': __import__('datetime').datetime.now().isoformat(),
            'achados': [],
            'injecoes': [],
            'concentracao': {
                'total': 0, 'densidade': 0,
                'regioes_concentradas': [],
                'severidade': 'CLEAN',
            },
            'texto_sanitizado': None,
        }

    # Executa detecções
    achados = detectar_invisible_unicode(texto)
    injecoes = detectar_injecao_em_invisiveis(texto, achados)
    concentracao = analisar_concentracao(achados, len(texto))

    return {
        'documento': caminho,
        'texto_len': len(texto),
        'timestamp': __import__('datetime').datetime.now().isoformat(),
        'achados': achados,
        'injecoes': injecoes,
        'concentracao': concentracao,
        'texto_sanitizado': sanitizar_unicode(texto) if achados else None,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Scanner de Unicode Invisível — Detecção de prompt injection\n'
                    'em documentos jurídicos via caracteres Unicode de largura zero.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        'documento',
        help='Caminho para o documento (PDF ou TXT)',
    )
    parser.add_argument(
        '--json', '-j',
        action='store_true',
        help='Saída em JSON (para processamento programático)',
    )
    parser.add_argument(
        '--sanitizar', '-s',
        action='store_true',
        help='Gerar versão sanitizada do texto (remove invisíveis)',
    )
    parser.add_argument(
        '--output', '-o',
        help='Salvar relatório em arquivo',
    )

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}')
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

    # Se solicitado, salva versão sanitizada
    if args.sanitizar and resultado.get('texto_sanitizado'):
        caminho_san = f'{os.path.splitext(args.documento)[0]}_sanitizado.txt'
        with open(caminho_san, 'w', encoding='utf-8') as f:
            f.write(resultado['texto_sanitizado'])
        print(f'\nTexto sanitizado salvo em: {caminho_san}')

    # Exit code para automação
    if resultado['concentracao']['severidade'] in ('ALTO', 'CRÍTICO'):
        sys.exit(2)  # Alerta
    elif resultado['injecoes']:
        sys.exit(1)  # Atenção
    else:
        sys.exit(0)  # Clean


if __name__ == '__main__':
    main()
