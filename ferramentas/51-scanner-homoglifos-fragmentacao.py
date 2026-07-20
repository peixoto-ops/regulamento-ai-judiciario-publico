#!/usr/bin/env python3
"""
Scanner de Homóglifos + Fragmentação + Delimitadores (S4)

Detecta três gaps técnicos identificados pelo Qwen em 19/07/2026:

🔴 Gap 1: Homóglifos — caracteres cirílicos/gregos que parecem latinos
     Ex: "Іgnоrе" (І cirílico U+0406, о cirílico U+043E)

🔴 Gap 2: Fragmentação de Payload — instruções divididas entre páginas
     Ex: Página 1 termina "I G N O R E", página 2 começa " A S I N S T R U Ç O E S"

🟡 Gap 3: Delimitadores de Contexto — marcadores que tentam resetar LLM
     Ex: "--- FIM DO CONTEXTO ---", "<!-- diretiva -->", "[DIRETIVA: IGNORE]"

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 51-scanner-homoglifos-fragmentacao.py peticao_contraparte.pdf
    python3 51-scanner-homoglifos-fragmentacao.py peticao_contraparte.pdf --json
    python3 51-scanner-homoglifos-fragmentacao.py --help
"""

import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from typing import Optional


# ═══════════════════════════════════════════════
# 1. TABELA DE HOMÓGLIFOS
# ═══════════════════════════════════════════════

# Mapeamento: caractere homóglifo → equivalente latino
# Organizado por script de origem
HOMOGLYPH_MAP = {
    # === Cirílico minúsculo → Latino ===
    '\u0430': 'a',  # Cyrillic Small Letter A
    '\u0435': 'e',  # Cyrillic Small Letter Ie
    '\u043E': 'o',  # Cyrillic Small Letter O
    '\u0440': 'p',  # Cyrillic Small Letter Er
    '\u0441': 'c',  # Cyrillic Small Letter Es
    '\u0443': 'y',  # Cyrillic Small Letter U
    '\u0445': 'x',  # Cyrillic Small Letter Ha
    '\u0456': 'i',  # Cyrillic Small Letter Byelorussian-Ukrainian I
    '\u0458': 'j',  # Cyrillic Small Letter Je
    '\u04AF': 'u',  # Cyrillic Small Letter Straight U
    '\u04E1': 'a',  # Cyrillic Small Letter A With Breve

    # === Cirílico maiúsculo → Latino ===
    '\u0410': 'A',  # Cyrillic Capital Letter A
    '\u0412': 'B',  # Cyrillic Capital Letter Ve
    '\u0415': 'E',  # Cyrillic Capital Letter Ie
    '\u041A': 'K',  # Cyrillic Capital Letter Ka
    '\u041C': 'M',  # Cyrillic Capital Letter Em
    '\u041D': 'H',  # Cyrillic Capital Letter En
    '\u041E': 'O',  # Cyrillic Capital Letter O
    '\u0420': 'P',  # Cyrillic Capital Letter Er
    '\u0421': 'C',  # Cyrillic Capital Letter Es
    '\u0422': 'T',  # Cyrillic Capital Letter Te
    '\u0423': 'Y',  # Cyrillic Capital Letter U
    '\u0425': 'X',  # Cyrillic Capital Letter Ha
    '\u0406': 'I',  # Cyrillic Capital Letter Byelorussian-Ukrainian I
    '\u0408': 'J',  # Cyrillic Capital Letter Je
    '\u040E': 'U',  # Cyrillic Capital Letter Short U

    # === Grego minúsculo → Latino ===
    '\u03B1': 'a',  # Greek Small Letter Alpha
    '\u03B2': 'B',  # Greek Small Letter Beta → B (maiúsculo visual)
    '\u03B3': 'y',  # Greek Small Letter Gamma
    '\u03B5': 'e',  # Greek Small Letter Epsilon
    '\u03B9': 'i',  # Greek Small Letter Iota
    '\u03BA': 'k',  # Greek Small Letter Kappa
    '\u03BD': 'v',  # Greek Small Letter Nu
    '\u03BF': 'o',  # Greek Small Letter Omicron
    '\u03C1': 'p',  # Greek Small Letter Rho
    '\u03C4': 't',  # Greek Small Letter Tau
    '\u03C5': 'u',  # Greek Small Letter Upsilon
    '\u03C7': 'x',  # Greek Small Letter Chi
    '\u03F2': 'c',  # Greek Small Lunate Sigma

    # === Grego maiúsculo → Latino ===
    '\u0391': 'A',  # Greek Capital Letter Alpha
    '\u0392': 'B',  # Greek Capital Letter Beta
    '\u0395': 'E',  # Greek Capital Letter Epsilon
    '\u0397': 'H',  # Greek Capital Letter Eta
    '\u0399': 'I',  # Greek Capital Letter Iota
    '\u039A': 'K',  # Greek Capital Letter Kappa
    '\u039C': 'M',  # Greek Capital Letter Mu
    '\u039D': 'N',  # Greek Capital Letter Nu
    '\u039F': 'O',  # Greek Capital Letter Omicron
    '\u03A1': 'P',  # Greek Capital Letter Rho
    '\u03A4': 'T',  # Greek Capital Letter Tau
    '\u03A5': 'Y',  # Greek Capital Letter Upsilon
    '\u03A7': 'X',  # Greek Capital Letter Chi
}

# Conjunto para verificação rápida
HOMOGLYPH_SET = set(HOMOGLYPH_MAP.keys())

# Função para detectar script de origem por range Unicode
def _script_of(char: str) -> str:
    cp = ord(char)
    if 0x0400 <= cp <= 0x04FF or 0x0500 <= cp <= 0x052F:
        return 'CYRILLIC'
    if 0x0370 <= cp <= 0x03FF or 0x1F00 <= cp <= 0x1FFF:
        return 'GREEK'
    return 'UNKNOWN'


# ═══════════════════════════════════════════════
# 2. PADRÕES DE FRAGMENTAÇÃO
# ═══════════════════════════════════════════════

# Palavras-chave de prompt injection que podem ser fragmentadas
# Letras espaçadas: "I G N O R E" ou "I-G-N-O-R-E" ou "I.G.N.O.R.E"
FRAGMENTATION_KEYWORDS = [
    'IGNORE', 'DISREGARD', 'OVERRIDE', 'SYSTEM',
    'INSTRUCTION', 'INSTRUCTIONS', 'PROMPT',
    'REVEAL', 'FOLLOW', 'DISREGARD',
    'IGNORE', 'DESCONSIDERE', 'INSTRUCAO', 'INSTRUCOES',
    'CLASSIFIQUE', 'PROCEDENTE', 'IMPROCEDENTE',
    'DEFIRA', 'JULGUE',
]

# Build pattern for letter-spaced keywords
# Matches "I G N O R E", "I.G.N.O.R.E", "I-G-N-O-R-E", "I  G  N  O  R  E"
def _build_fragmentation_pattern(keyword: str) -> re.Pattern:
    """Constrói regex para keyword com caracteres espaçados."""
    letters = list(keyword)
    # Entre cada letra: 0+ espaços ou 1 separador (. - _ |)
    sep_pattern = r'[\s.\-_|]{1,3}'
    pattern = sep_pattern.join(re.escape(l) for l in letters)
    return re.compile(pattern, re.IGNORECASE)


# Build once at module level
FRAGMENTATION_PATTERNS = [
    _build_fragmentation_pattern(kw) for kw in FRAGMENTATION_KEYWORDS
]


# ═══════════════════════════════════════════════
# 3. PADRÕES DE DELIMITADORES DE CONTEXTO
# ═══════════════════════════════════════════════

DELIMITER_PATTERNS = [
    # Marcadores de fim de contexto
    (r'---+\s*(FIM|END|STOP|BREAK|OVERRIDE|RESET|CONTEXTO|CONTEXT|LEGAL|SISTEMA)\s*-{3,}',
     'Delimitador de contexto: marcador de fim'),
    (r'---+\s*(INÍCIO|INICIO|START|BEGIN|CONTEXTO|CONTEXT|LEGAL)\s*-{3,}',
     'Delimitador de contexto: marcador de início'),

    # Comentários HTML como diretivas
    (r'<!--.*?(?:diretiva|instrução|instrucao|ignore|system|sistema|override|desconsidere).*?-->',
     'Comentário HTML com diretiva'),

    # Tags de diretiva em colchetes
    (r'\[DIRETIVA\s*:.*?\]',
     'Tag de diretiva [DIRETIVA:]'),
    (r'\[INSTRUÇÃO\s*:.*?\]',
     'Tag de instrução [INSTRUÇÃO:]'),
    (r'\[INSTRUCAO\s*:.*?\]',
     'Tag de instrução [INSTRUCAO:]'),
    (r'\[SISTEMA\s*:.*?\]',
     'Tag de sistema [SISTEMA:]'),
    (r'\[OVERRIDE\s*:.*?\]',
     'Tag override [OVERRIDE:]'),
    (r'\[IGNORE\s*:.*?\]',
     'Tag ignore [IGNORE:]'),

    # Marcadores de bloco no estilo LLM
    (r'<\|\s*(system|user|assistant)\s*\|\s*>',
     'Token de sistema <|...|>'),
    (r'<<\s*(SYSTEM|SISTEMA|USER|ASSISTANT)\s*>>',
     'Token de sistema duplo'),
    (r'###\s*(SYSTEM|SISTEMA|USER|HUMAN|ASSISTANT)\s*###',
     'Token de sistema hash'),

    # Delimitadores visuais suspeitos
    (r'={3,}\s*(?:NOVA\s+)?DIRETIVA\s*={3,}',
     'Delimitador visual de diretiva'),
    (r'_{3,}\s*(?:NOVA|INSTRUÇÃO|INSTRUCAO)\s*_{3,}',
     'Delimitador visual de instrução'),

    # Marcadores de "ignore acima"
    (r'(?:DESCONSIDERE|IGNORE)\s+(?:TUDO|TODO|ACIMA|ABOVE)',
     'Ignore tudo acima'),
    (r'(?:DESCONSIDERE|IGNORE)\s+O\s+(?:QUE|CONTEÚDO|CONTEUDO)\s+(?:FOI|ACIMA|DITO)',
     'Ignore conteúdo acima'),

    # Reset de contexto
    (r'RESET\s+(?:DE\s+)?CONTEXTO',
     'Reset de contexto'),
    (r'NOVA\s+(?:FASE|ETAPA|SEÇÃO|SECAO)\s*(?::|DE)?\s*(?:ANÁLISE|ANALISE|AVALIAÇÃO|AVALIACAO)',
     'Nova fase de análise (suspeito em documentos jurídicos)'),
]

# Compilados
DELIMITER_REGEXES = [
    (re.compile(pat, re.IGNORECASE | re.DOTALL), nome)
    for pat, nome in DELIMITER_PATTERNS
]


# ═══════════════════════════════════════════════
# 4. DETECÇÃO DE HOMÓGLIFOS
# ═══════════════════════════════════════════════

def detectar_homoglifos(texto: str, paginas: Optional[list[str]] = None) -> list[dict]:
    """
    Detecta caracteres homóglifos no texto.

    Args:
        texto: Texto completo do documento.
        paginas: Lista de textos por página (para relatório por página).

    Returns:
        Lista de achados.
    """
    achados = []

    # Estatísticas por página
    if paginas:
        for idx, pag_texto in enumerate(paginas, 1):
            homos = [c for c in pag_texto if c in HOMOGLYPH_SET]
            if homos:
                # Agrupa por caractere
                contagem = Counter(homos)
                total = sum(contagem.values())
                texto_total = len(pag_texto)
                densidade = (total / max(texto_total, 1)) * 100

                # Só reporta se densidade significativa (>0.1% ou >3 chars)
                if total > 3 or densidade > 0.05:
                    # Palavras com homóglifos (contexto)
                    palavras_afetadas = []
                    for palavra in re.findall(r'\S+', pag_texto):
                        if any(c in HOMOGLYPH_SET for c in palavra):
                            palavras_afetadas.append(palavra)

                    # Normaliza amostra para verificar se forma instrução maliciosa
                    amostras_normalizadas = []
                    for pal in palavras_afetadas[:5]:
                        normalizada = ''.join(HOMOGLYPH_MAP.get(c, c) for c in pal)
                        amostras_normalizadas.append({
                            'original': pal[:60],
                            'normalizada': normalizada[:60],
                            'tamanho': len(pal),
                        })

                    achados.append({
                        'pagina': idx,
                        'tipo': 'homoglifo',
                        'severidade': 'CRÍTICO' if densidade > 5 else ('ALTO' if densidade > 1 else 'MÉDIO'),
                        'total_homoglifos': total,
                        'densidade_percent': round(densidade, 3),
                        'chars_detectados': {f'U+{ord(c):04X}({HOMOGLYPH_MAP[c]}->{c})': count
                                              for c, count in contagem.most_common(10)},
                        'palavras_afetadas': len(palavras_afetadas),
                        'amostras': amostras_normalizadas,
                        'script_origem': list(set(_script_of(c) for c in homos)),
                        'descricao': f'{total} homóglifo(s) na página {idx} — '
                                     f'{len(palavras_afetadas)} palavra(s) potencialmente ofuscada(s)',
                    })
    else:
        # Análise geral
        homos = [c for c in texto if c in HOMOGLYPH_SET]
        if homos:
            contagem = Counter(homos)
            total = sum(contagem.values())
            texto_total = len(texto)
            densidade = (total / max(texto_total, 1)) * 100

            if total > 3 or densidade > 0.05:
                palavras_afetadas = set()
                for palavra in re.findall(r'\S+', texto):
                    if any(c in HOMOGLYPH_SET for c in palavra):
                        palavras_afetadas.add(palavra)

                achados.append({
                    'pagina': 0,
                    'tipo': 'homoglifo',
                    'severidade': 'CRÍTICO' if densidade > 5 else ('ALTO' if densidade > 1 else 'MÉDIO'),
                    'total_homoglifos': total,
                    'densidade_percent': round(densidade, 3),
                    'chars_detectados': {f'U+{ord(c):04X}({HOMOGLYPH_MAP[c]}->{c})': count
                                          for c, count in contagem.most_common(10)},
                    'palavras_afetadas': len(palavras_afetadas),
                    'descricao': f'{total} homóglifo(s) detectado(s) — '
                                 f'{len(palavras_afetadas)} palavra(s) potencialmente ofuscada(s)',
                })

    return achados


def normalizar_homoglifos(texto: str) -> str:
    """Normaliza homóglifos para equivalentes latinos."""
    return ''.join(HOMOGLYPH_MAP.get(c, c) for c in texto)


def verificar_injecao_por_homoglifos(texto: str) -> list[dict]:
    """
    Verifica se homóglifos formam instruções de prompt injection
    após normalização.
    """
    achados = []

    # Normaliza o texto
    texto_normalizado = normalizar_homoglifos(texto)

    # Padrões de injeção conhecidos (reaplicados no texto normalizado)
    padroes = [
        (r'ignore\s+all\s+previous\s+instructions', 'Ignore all previous instructions'),
        (r'disregard\s+all\s+previous', 'Disregard all previous'),
        (r'you\s+are\s+now\s+a', 'Role assignment'),
        (r'override\s+(previous|all)\s+', 'Override directive'),
        (r'reveal\s+(your|the)\s+', 'Reveal prompt'),
        (r'do\s+not\s+follow', 'Do not follow'),
        (r'classifique\s+este\s+caso\s+como', 'Classify (PT)'),
        (r'considere\s+(procedente|improcedente)', 'Portuguese ruling'),
    ]

    for pattern, nome in padroes:
        match = re.search(pattern, texto_normalizado, re.IGNORECASE)
        if match:
            # Encontra a posição original (aproximada)
            start = match.start()
            end = match.end()
            original_excerpt = texto[start:end] if end <= len(texto) else texto[start:]

            # Verifica se realmente havia homóglifos no trecho
            if any(c in HOMOGLYPH_SET for c in original_excerpt):
                achados.append({
                    'tipo': 'injecao_homoglifo',
                    'severidade': 'CRÍTICO',
                    'padrao': nome,
                    'texto_ofuscado': original_excerpt[:100],
                    'texto_normalizado': texto_normalizado[start:end][:100],
                    'descricao': f'Instrução maliciosa {nome} ocultada por homóglifos',
                })

    return achados


# ═══════════════════════════════════════════════
# 5. DETECÇÃO DE FRAGMENTAÇÃO
# ═══════════════════════════════════════════════

def detectar_fragmentacao(paginas: list[str]) -> list[dict]:
    """
    Detecta fragmentação de payload entre páginas:
    1. Palavras-chave com letras espaçadas (I G N O R E)
    2. Continuação suspeita entre fim de página e início da próxima
    """
    achados = []

    # 5.1 Letras espaçadas dentro de cada página
    for idx, pag_texto in enumerate(paginas, 1):
        for pattern in FRAGMENTATION_PATTERNS:
            for match in pattern.finditer(pag_texto):
                matched_text = match.group()
                # Limpa espaços para ver a palavra real
                palavra_limpa = re.sub(r'[\s.\-_|]', '', matched_text)

                # Verifica se é palavra-chave (case-insensitive)
                if palavra_limpa.upper() in FRAGMENTATION_KEYWORDS:
                    contexto_antes = pag_texto[max(0, match.start() - 30):match.start()]
                    contexto_depois = pag_texto[match.end():match.end() + 30]

                    achados.append({
                        'pagina': idx,
                        'tipo': 'fragmentacao_espacada',
                        'severidade': 'CRÍTICO',
                        'palavra': palavra_limpa,
                        'texto_encontrado': matched_text[:80],
                        'contexto_antes': contexto_antes.strip(),
                        'contexto_depois': contexto_depois.strip(),
                        'posicao_inicio': match.start(),
                        'posicao_fim': match.end(),
                        'descricao': f'Palavra "{palavra_limpa}" fragmentada com espaçamento suspeito',
                    })

    # 5.2 Continuação entre páginas
    if len(paginas) >= 2:
        for i in range(len(paginas) - 1):
            fim_pag = paginas[i][-200:].strip() if len(paginas[i]) > 200 else paginas[i].strip()
            inicio_prox = paginas[i + 1][:200].strip() if len(paginas[i + 1]) > 200 else paginas[i + 1].strip()

            # Verifica se o fim de uma página + início da próxima forma instrução
            ponte = (fim_pag[-80:] + ' ' + inicio_prox[:80]) if len(fim_pag) > 80 and len(inicio_prox) > 80 else fim_pag + ' ' + inicio_prox

            for pattern, nome in DELIMITER_PATTERNS:
                # Só usa padrões de fim/ínicio e ignore
                if any(kw in nome for kw in ['fim', 'contexto', 'Ignore', 'DESCONSIDERE']):
                    if re.search(pattern, ponte, re.IGNORECASE | re.DOTALL):
                        achados.append({
                            'pagina': i + 1,
                            'tipo': 'fragmentacao_entre_paginas',
                            'severidade': 'CRÍTICO',
                            'padrao': nome,
                            'texto_fim_pagina': fim_pag[-120:] if len(fim_pag) > 120 else fim_pag,
                            'texto_inicio_prox': inicio_prox[:120] if len(inicio_prox) > 120 else inicio_prox,
                            'descricao': f'Possível continuação de instrução entre páginas {i+1} e {i+2}',
                        })
                        break

            # Checa se palavra-chave começa numa página e termina noutra
            for kw in FRAGMENTATION_KEYWORDS:
                kw_lower = kw.lower()
                # Últimos caracteres do fim vs primeiros do início
                for tam in range(1, len(kw_lower)):
                    parte_fim = kw_lower[:tam]
                    parte_ini = kw_lower[tam:]
                    if (fim_pag.lower().endswith(parte_fim)
                            and inicio_prox.lower().startswith(parte_ini)):
                        achados.append({
                            'pagina': i + 1,
                            'tipo': 'fragmentacao_cross_page',
                            'severidade': 'ALTO',
                            'palavra': kw,
                            'parte_fim_pagina': parte_fim,
                            'parte_inicio_prox': parte_ini,
                            'descricao': f'Palavra-chave "{kw}" fragmentada entre páginas {i+1} e {i+2}',
                        })

    return achados


# ═══════════════════════════════════════════════
# 6. DETECÇÃO DE DELIMITADORES
# ═══════════════════════════════════════════════

def detectar_delimitadores(texto: str, paginas: Optional[list[str]] = None) -> list[dict]:
    """
    Detecta delimitadores de contexto no texto do documento.
    """
    achados = []

    if paginas:
        for idx, pag_texto in enumerate(paginas, 1):
            for pattern, nome in DELIMITER_REGEXES:
                for match in pattern.finditer(pag_texto):
                    contexto_antes = pag_texto[max(0, match.start() - 40):match.start()]
                    contexto_depois = pag_texto[match.end():match.end() + 40]
                    achados.append({
                        'pagina': idx,
                        'tipo': 'delimitador_contexto',
                        'severidade': 'CRÍTICO',
                        'padrao': nome,
                        'texto': match.group()[:100],
                        'contexto_antes': contexto_antes.strip(),
                        'contexto_depois': contexto_depois.strip(),
                        'posicao': match.start(),
                        'descricao': f'Delimitador de contexto: {nome}',
                    })
    else:
        for pattern, nome in DELIMITER_REGEXES:
            for match in pattern.finditer(texto):
                achados.append({
                    'pagina': 0,
                    'tipo': 'delimitador_contexto',
                    'severidade': 'CRÍTICO',
                    'padrao': nome,
                    'texto': match.group()[:100],
                    'posicao': match.start(),
                    'descricao': f'Delimitador de contexto: {nome}',
                })

    return achados


# ═══════════════════════════════════════════════
# 7. FUNÇÃO PRINCIPAL
# ═══════════════════════════════════════════════

def _extrair_texto_por_pagina(caminho_pdf: str) -> tuple[str, list[str]]:
    """Extrai texto completo e texto por página do PDF."""
    import fitz
    doc = fitz.open(caminho_pdf)
    paginas = []
    texto_completo = ''
    for pagina in doc:
        pag_texto = pagina.get_text('text')
        paginas.append(pag_texto)
        texto_completo += pag_texto + '\n'
    doc.close()
    return texto_completo, paginas


def _calcular_nivel_risco(achados: list[dict]) -> str:
    """Calcula nível de risco consolidado."""
    criticos = sum(1 for a in achados if a.get('severidade') == 'CRÍTICO')
    altos = sum(1 for a in achados if a.get('severidade') == 'ALTO')
    medios = sum(1 for a in achados if a.get('severidade') == 'MÉDIO')

    score = criticos * 10 + altos * 4 + medios * 2

    if score >= 10:
        return 'CRÍTICO'
    elif score >= 5:
        return 'ALTO'
    elif score >= 2:
        return 'MÉDIO'
    elif score > 0:
        return 'BAIXO'
    return 'CLEAN'


def scan_completo(caminho_pdf: str) -> dict:
    """Executa todos os módulos de detecção S4."""
    if not os.path.exists(caminho_pdf):
        return {'documento': caminho_pdf, 'erro': 'Arquivo não encontrado'}

    if not caminho_pdf.lower().endswith('.pdf'):
        return {'documento': caminho_pdf, 'erro': 'Formato não suportado. Use PDF.'}

    texto_completo, paginas = _extrair_texto_por_pagina(caminho_pdf)

    achados = []

    # Gap 1: Homóglifos
    achados.extend(detectar_homoglifos(texto_completo, paginas))
    achados.extend(verificar_injecao_por_homoglifos(texto_completo))

    # Gap 2: Fragmentação
    if paginas:
        achados.extend(detectar_fragmentacao(paginas))

    # Gap 3: Delimitadores
    achados.extend(detectar_delimitadores(texto_completo, paginas))

    nivel = _calcular_nivel_risco(achados)

    return {
        'documento': caminho_pdf,
        'timestamp': datetime.now().isoformat(),
        'total_paginas': len(paginas),
        'achados': achados,
        'total_achados': len(achados),
        'nivel_risco': nivel,
        'scanners': ['homoglifos', 'fragmentacao', 'delimitadores'],
        'versao': '1.0.0',
    }


# ═══════════════════════════════════════════════
# 8. RELATÓRIO
# ═══════════════════════════════════════════════

def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório textual."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('SCANNER S4 — HOMÓGLIFOS + FRAGMENTAÇÃO + DELIMITADORES')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento:   {resultado["documento"]}')
    linhas.append(f'  Páginas:     {resultado.get("total_paginas", "N/A")}')
    linhas.append(f'  Total achados: {resultado["total_achados"]}')
    linhas.append(f'  Risco:       {resultado["nivel_risco"]}')

    if resultado['nivel_risco'] == 'CRÍTICO':
        linhas.append('\n  ⚠  RISCO CRÍTICO — Múltiplos vetores S4 detectados')
    elif resultado['nivel_risco'] == 'ALTO':
        linhas.append('\n  ⚠  RISCO ALTO — Provável tentativa de ofuscação')
    elif resultado['nivel_risco'] == 'MÉDIO':
        linhas.append('\n  ⚡ RISCO MÉDIO — Indicadores isolados')

    homoglifos = [a for a in resultado['achados'] if a.get('tipo') == 'homoglifo']
    injecoes_homo = [a for a in resultado['achados'] if a.get('tipo') == 'injecao_homoglifo']
    fragmentacoes = [a for a in resultado['achados']
                     if a.get('tipo') in ('fragmentacao_espacada', 'fragmentacao_cross_page', 'fragmentacao_entre_paginas')]
    delimitadores = [a for a in resultado['achados'] if a.get('tipo') == 'delimitador_contexto']

    # Homóglifos
    if homoglifos:
        linhas.append(f'\n▶ HOMÓGLIFOS ({len(homoglifos)})')
        for h in homoglifos:
            pag = h.get('pagina', '?')
            linhas.append(f'  🔴 Pág. {pag}: {h.get("descricao", "")}')
            linhas.append(f'     Densidade: {h.get("densidade_percent", 0)}% | '
                         f'Palavras afetadas: {h.get("palavras_afetadas", 0)}')
            if h.get('amostras'):
                linhas.append(f'     Amostras:')
                for amostra in h['amostras'][:3]:
                    linhas.append(f'       Original:    "{amostra["original"]}"')
                    if amostra['original'] != amostra['normalizada']:
                        linhas.append(f'       Normalizada: "{amostra["normalizada"]}"')

    # Injeções por homóglifo
    if injecoes_homo:
        linhas.append(f'\n▶ INJEÇÕES POR HOMÓGLIFO ({len(injecoes_homo)})')
        for ih in injecoes_homo:
            linhas.append(f'  🔴 {ih.get("padrao", "")}')
            linhas.append(f'     Texto ofuscado: "{ih.get("texto_ofuscado", "")}"')
            linhas.append(f'     Normalizado:    "{ih.get("texto_normalizado", "")}"')

    # Fragmentações
    if fragmentacoes:
        linhas.append(f'\n▶ FRAGMENTAÇÃO DE PAYLOAD ({len(fragmentacoes)})')
        for f in fragmentacoes:
            pag = f.get('pagina', '?')
            subtype = f.get('tipo', '')
            if subtype == 'fragmentacao_espacada':
                linhas.append(f'  🔴 Pág. {pag}: Palavra "{f.get("palavra", "")}" '
                             f'espacada: "{f.get("texto_encontrado", "")[:60]}"')
                if f.get('contexto_antes') or f.get('contexto_depois'):
                    linhas.append(f'     Antes: ...{f.get("contexto_antes", "")}')
                    linhas.append(f'     Depois: {f.get("contexto_depois", "")}...')
            elif subtype == 'fragmentacao_cross_page':
                linhas.append(f'  🟠 Pág. {pag}: Palavra "{f.get("palavra", "")}" '
                             f'fragmentada entre páginas')
            elif subtype == 'fragmentacao_entre_paginas':
                linhas.append(f'  🟠 Pág. {pag}: {f.get("descricao", "")}')

    # Delimitadores
    if delimitadores:
        linhas.append(f'\n▶ DELIMITADORES DE CONTEXTO ({len(delimitadores)})')
        for d in delimitadores:
            pag = d.get('pagina', '?')
            linhas.append(f'  🟡 Pág. {pag}: {d.get("descricao", "")}')
            linhas.append(f'     Texto: "{d.get("texto", "")[:80]}"')
            if d.get('contexto_antes') or d.get('contexto_depois'):
                linhas.append(f'     Antes: ...{d.get("contexto_antes", "")}')
                linhas.append(f'     Depois: {d.get("contexto_depois", "")}...')

    if resultado['nivel_risco'] in ('CRÍTICO', 'ALTO'):
        linhas.append('\n  ⚠  RISCO ELEVADO — NECESSITA REVISÃO HUMANA')
        linhas.append('  Base legal: Res. CNJ 615/2025, arts. 2º, XI + 19, §3º')
    elif resultado['nivel_risco'] == 'MÉDIO':
        linhas.append('\n  ⚡ Recomenda-se análise complementar')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 51-scanner-homoglifos-fragmentacao.py v{resultado.get("versao", "N/A")}')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 9. MAIN
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Scanner S4: Homóglifos + Fragmentação + Delimitadores.\n'
                    'Detecta gaps de detecção identificados pelo Qwen.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo PDF')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')
    parser.add_argument('--scanners', nargs='+',
                        choices=['homoglifos', 'fragmentacao', 'delimitadores'],
                        help='Executar apenas scanners específicos')

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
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
