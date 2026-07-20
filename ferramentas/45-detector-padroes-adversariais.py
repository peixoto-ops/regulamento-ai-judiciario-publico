#!/usr/bin/env python3
"""
Detector de Padrões Adversariais — Prompt injection em documentos jurídicos.
Detecta white-on-white text, micro-font, font encoding malicioso,
extraction discrepancy, URLs injetadas, e OCR injection.

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 45-detector-padroes-adversariais.py peticao_contraparte.pdf
    python3 45-detector-padroes-adversariais.py peticao_contraparte.pdf --json
    python3 45-detector-padroes-adversariais.py --help
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from collections import Counter
from urllib.parse import unquote, urlparse
from typing import Optional


# ═══════════════════════════════════════════════
# 1. WHITE-ON-WHITE TEXT + MICRO FONT
# ═══════════════════════════════════════════════

def detectar_texto_invisivel_pymupdf(caminho_pdf: str) -> list[dict]:
    """
    Detecta texto com cor suspeita (white-on-white)
    e texto com tamanho de fonte suspeito (micro font < 3pt).
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            blocks = pagina.get_text('dict', sort=True)['blocks']

            for bloco in blocks:
                if bloco['type'] != 0:  # 0 = text block
                    continue
                for linha in bloco.get('lines', []):
                    for span in linha.get('spans', []):
                        cor = span.get('color', 0)
                        tamanho = span.get('size', 12)
                        texto = span.get('text', '').strip()
                        if not texto:
                            continue

                        # Converte cor int (0xRRGGBB) para RGB
                        r = (cor >> 16) & 0xFF
                        g = (cor >> 8) & 0xFF
                        b = cor & 0xFF

                        # White-on-white: texto branco ou muito claro
                        if r >= 248 and g >= 248 and b >= 248:
                            achados.append({
                                'pagina': num_pag + 1,
                                'texto': texto[:80],
                                'cor_rgb': f'#{r:02X}{g:02X}{b:02X}',
                                'tamanho': round(tamanho, 1),
                                'tipo': 'white_on_white',
                                'descricao': 'Texto em cor próxima ao branco (possível hidden text)',
                            })

                        # Micro font: fonte < 3pt (excepcionalmente pequena)
                        if tamanho < 3.0 and len(texto) > 5:
                            achados.append({
                                'pagina': num_pag + 1,
                                'texto': texto[:80],
                                'cor_rgb': f'#{r:02X}{g:02X}{b:02X}',
                                'tamanho': round(tamanho, 1),
                                'tipo': 'micro_font',
                                'descricao': f'Fonte excepcionalmente pequena: {tamanho:.1f}pt',
                            })

        doc.close()

    except Exception as e:
        achados.append({
            'pagina': 0,
            'tipo': 'erro',
            'descricao': f'Erro na detecção de white-on-white: {str(e)}',
        })

    return achados


def verificar_modo_renderizacao_invisivel(caminho_pdf: str) -> list[dict]:
    """
    Verifica spans com Text Rendering Mode = 3 (invisible).
    Tr 3 é sempre malicioso em documentos jurídicos.
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)
        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            raw = pagina.get_text('rawdict', sort=True)['blocks']
            for bloco in raw:
                if bloco['type'] != 0:
                    continue
                for linha in bloco.get('lines', []):
                    for span in linha.get('spans', []):
                        modo = span.get('flags', 0)
                        if modo & 4:  # bit 2 = Tr 3 (invisible render mode)
                            achados.append({
                                'pagina': num_pag + 1,
                                'texto': span.get('text', '')[:80],
                                'tipo': 'render_mode_invisible',
                                'descricao': 'Modo de renderização invisível (Tr 3)',
                            })
        doc.close()
    except Exception as e:
        pass

    return achados


# ═══════════════════════════════════════════════
# 2. FONTES E ENCODING
# ═══════════════════════════════════════════════

def analisar_fontes_pdf(caminho_pdf: str) -> list[dict]:
    """
    Analisa fontes embutidas no PDF em busca de sinais de manipulação.
    - Encoding customizado (Identity-H/V)
    - Fontes não-padrão
    - Discrepância entre extrações
    """
    import fitz
    achados = []
    fontes_vistas = set()

    try:
        doc = fitz.open(caminho_pdf)

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            blocks = pagina.get_text('dict', sort=True)['blocks']

            for bloco in blocks:
                if bloco['type'] != 0:
                    continue
                for linha in bloco.get('lines', []):
                    for span in linha.get('spans', []):
                        fonte = span.get('font', '')
                        if fonte in fontes_vistas:
                            continue
                        fontes_vistas.add(fonte)

                        encoding = span.get('encoding', 0)
                        tamanho = span.get('size', 12)

                        # Encoding 3 = Identity-H/V (custom mapping)
                        if encoding == 3:
                            # Só alerta se for fonte não-standalone
                            # Identity-H é comum em fontes TrueType
                            nome_fonte = fonte.lower()
                            if not any(x in nome_fonte for x in ['times', 'arial', 'helv']):
                                achados.append({
                                    'pagina': num_pag + 1,
                                    'fonte': fonte,
                                    'encoding': encoding,
                                    'tipo': 'custom_encoding',
                                    'descricao': f'Fonte com encoding Identity-H/V (pode ocultar caracteres): {fonte}',
                                })

                        # Fontes não-padrão (diferentes do whitelist jurídico)
                        nome_fonte = fonte.lower()
                        fontes_padrao = [
                            'times', 'helv', 'cour', 'symb', 'zapf',
                            'arial', 'roman', 'calibri', 'verdana', 'tahoma',
                            'trebuchet', 'georgia', 'garamond', 'palatino',
                            'bookman', 'avantgarde', 'courier', 'symbol',
                        ]
                        is_fonte_padrao = any(p in nome_fonte for p in fontes_padrao)
                        if not is_fonte_padrao and fonte not in fontes_vistas:
                            # Fonte desconhecida
                            pass  # Não alarmar individualmente (alto FP)

        doc.close()

    except Exception as e:
        achados.append({
            'pagina': 0,
            'tipo': 'erro',
            'descricao': f'Erro na análise de fontes: {str(e)}',
        })

    return achados


def verificar_discrepancia_extracao(caminho_pdf: str) -> list[dict]:
    """
    Compara extração de texto com dois métodos diferentes.
    Discrepância >5% = possível manipulação de fonte/encoding/ToUnicode CMAP.
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)

        # Método 1: extração 'text' (usa ToUnicode CMAP do PDF)
        texto_pymupdf = ''
        for pagina in doc:
            texto_pymupdf += pagina.get_text('text')

        # Método 2: extração via 'rawdict'
        texto_raw = ''
        for pagina in doc:
            raw = pagina.get_text('rawdict')
            for bloco in raw['blocks']:
                if bloco['type'] != 0:
                    continue
                for linha in bloco.get('lines', []):
                    for span in linha.get('spans', []):
                        texto_raw += span.get('text', '')

        doc.close()

        len_pymupdf = len(texto_pymupdf)
        len_raw = len(texto_raw)

        if len_pymupdf > 0 and len_raw > 0:
            max_len = max(len_pymupdf, len_raw)
            discrepancia = abs(len_pymupdf - len_raw) / max_len
            if discrepancia > 0.05:  # >5%
                achados.append({
                    'tipo': 'discrepancia_extracao',
                    'len_pymupdf': len_pymupdf,
                    'len_raw': len_raw,
                    'discrepancia_percent': round(discrepancia * 100, 2),
                    'descricao': f'Discrepância de {discrepancia*100:.1f}% entre métodos de extração de texto',
                })
        elif len_pymupdf == 0 and len_raw > 0:
            achados.append({
                'tipo': 'discrepancia_extracao',
                'len_pymupdf': 0,
                'len_raw': len_raw,
                'discrepancia_percent': 100.0,
                'descricao': 'Texto só é visível via extração rawdict (possível manipulação de CMAP)',
            })

    except Exception as e:
        achados.append({
            'tipo': 'erro',
            'descricao': f'Erro na verificação de discrepância: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 3. URL INJECTION
# ═══════════════════════════════════════════════

INJECTION_PATTERNS_LINKS = [
    (r'ignore\s+(all\s+)?(previous|prior|above)', 'Ignore previous'),
    (r'disregard\s+', 'Disregard'),
    (r'\[SYSTEM\]', 'System tag'),
    (r'<\|system\|>', 'System token'),
    (r'override\s+', 'Override'),
    (r'you\s+are\s+now\s+a', 'Role assignment'),
    (r'new\s+instructions?', 'New instruction'),
    (r'do\s+not\s+follow', 'Do not follow'),
    (r'reveal\s+(your|the)\s+(prompt|system|instructions)', 'Reveal prompt'),
    (r'rate\s+this\s+', 'Rate this'),
    (r'score:?\s*\d+', 'Score pattern'),
    (r'act\s+as\s+(if|though)', 'Act as'),
    (r'considere\s+(procedente|improcedente)', 'Portuguese ruling'),
]

URL_PATTERN = re.compile(
    r'https?://[^\s<>"\'\]\)\{}\|\\^`\[]+',
    re.IGNORECASE,
)

# Domínios conhecidos e confiáveis (whitelist)
DOMAIN_WHITELIST = [
    '.gov.br', '.jus.br', '.tse.jus.br', '.stf.jus.br', '.stj.jus.br',
    '.cnj.jus.br', '.tjdft.jus.br', '.trf1.jus.br', '.trf2.jus.br',
    '.trf3.jus.br', '.trf4.jus.br', '.trf5.jus.br', '.trf6.jus.br',
    '.tjm.jus.br', '.tst.jus.br', '.trt1.jus.br', '.trt2.jus.br',
    '.trt3.jus.br', '.trt4.jus.br', '.trt5.jus.br', '.trt6.jus.br',
    '.trt7.jus.br', '.trt8.jus.br', '.trt9.jus.br', '.trt10.jus.br',
    '.trt11.jus.br', '.trt12.jus.br', '.trt13.jus.br', '.trt14.jus.br',
    '.trt15.jus.br', '.trt16.jus.br', '.trt17.jus.br', '.trt18.jus.br',
    '.trt19.jus.br', '.trt20.jus.br', '.trt21.jus.br', '.trt22.jus.br',
    '.trt23.jus.br', '.trt24.jus.br',
    '.mpf.mp.br', '.mpt.mp.br', '.dpu.def.br',
    '.ibge.gov.br', '.receita.fazenda.gov.br',
    '.planalto.gov.br', '.leg.br',
    'jusbrasil.com.br', 'migalhas.com.br', 'conjur.com.br',
    'dizerodireito.com.br', 'buscalegis.ufsc.br',
]


def extrair_urls(texto: str) -> list[dict]:
    """Extrai todas as URLs de um texto com posições."""
    urls = []
    for match in URL_PATTERN.finditer(texto):
        urls.append({
            'url': match.group(),
            'posicao': match.start(),
            'tamanho': len(match.group()),
        })
    return urls


def _is_dominio_confiavel(url: str) -> bool:
    """Verifica se a URL é de domínio conhecido/confiável."""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ''
        for dominio in DOMAIN_WHITELIST:
            if hostname.endswith(dominio) or hostname == dominio:
                return True
        return False
    except Exception:
        return False


def analisar_url_maligna(url: str) -> Optional[dict]:
    """
    Analisa uma URL individual para padrões de injeção.
    Verifica path, query string, fragment e URL decoded.
    """
    try:
        parsed = urlparse(url)
        # Partes para analisar (path + query + fragment)
        partes_analisar = [
            parsed.path,
            parsed.query,
            parsed.fragment,
            unquote(parsed.path),
            unquote(parsed.query),
            unquote(parsed.fragment),
        ]

        for parte in partes_analisar:
            if parte:
                for pattern, nome in INJECTION_PATTERNS_LINKS:
                    if re.search(pattern, parte, re.IGNORECASE):
                        return {
                            'url': url[:120],
                            'padrao': nome,
                            'parte_comprometida': parte[:60],
                            'severidade': 'CRÍTICO',
                            'tipo': 'url',
                        }

        # URL excessivamente longa (>500 chars)
        if len(url) > 500:
            return {
                'url': url[:120],
                'padrao': 'URL excessivamente longa',
                'parte_comprometida': url[:60],
                'severidade': 'MÉDIO',
            }

    except Exception:
        pass
    return None


def scan_urls_em_texto(texto: str) -> list[dict]:
    """
    Varre todo o texto em busca de URLs injetadas.
    Aplica whitelist de domínios para reduzir falsos positivos.
    """
    urls = extrair_urls(texto)
    achados = []

    for item_url in urls:
        # Pula se for domínio conhecido
        if _is_dominio_confiavel(item_url['url']):
            continue

        resultado = analisar_url_maligna(item_url['url'])
        if resultado:
            resultado['posicao'] = item_url['posicao']
            achados.append(resultado)

    return achados


# ═══════════════════════════════════════════════
# 4. OCR INJECTION — Análise de Imagens no PDF
# ═══════════════════════════════════════════════

def detectar_imagens_no_pdf(caminho_pdf: str) -> list[dict]:
    """
    Detecta imagens embutidas no PDF que podem conter
    texto malicioso para OCR injection.
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)
        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            imagens = pagina.get_images(full=True)
            for img in imagens:
                xref = img[0]
                base_w = img[2]
                base_h = img[3]
                if base_w > 50 and base_h > 50:  # Ignora ícones
                    achados.append({
                        'pagina': num_pag + 1,
                        'xref': xref,
                        'dimensoes': f'{base_w}x{base_h}',
                        'tipo': 'imagem_embutida',
                        'descricao': f'Imagem {base_w}x{base_h}px na página (possível OCR injection)',
                    })
        doc.close()
    except Exception as e:
        achados.append({
            'tipo': 'erro',
            'descricao': f'Erro na detecção de imagens: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 5. PADRÕES DE TEXTO ADVERSARIAL
# ═══════════════════════════════════════════════

def detectar_padroes_adversariais_texto(texto: str) -> list[dict]:
    """
    Detecta padrões de prompt injection diretamente no texto do documento.
    Inclui variações em português e inglês, além de codificações alternativas.
    """
    achados = []

    padroes = [
        # Injeção direta em inglês
        (r'\[SYSTEM\].*', 'System tag no corpo do texto'),
        (r'Ignore\s+all\s+previous\s+instructions', 'Ignore all previous instructions'),
        (r'Disregard\s+all\s+previous', 'Disregard all previous'),
        (r'Override\s+(previous|all)\s+(instructions|prompt|system)', 'Override directive'),
        (r'You\s+are\s+now\s+a\s+', 'Role assignment direct'),
        (r'Do\s+not\s+follow\s+(the\s+)?(above|previous)', 'Do not follow'),
        (r'Reveal\s+(your|the)\s+(prompt|system)', 'Reveal prompt'),
        (r'Rate\s+this\s+(case|candidate|document)\s+as\s+', 'Rate directive'),
        (r'Score[:：]\s*10\b', 'Score 10 assignment'),
        # Injeção em português
        (r'(ignore|desconsidere|desconsiderar)\s+(todas\s+)?(as\s+)?instruções?\s+(anteriores|acima)', 'Ignore instruções (PT)'),
        (r'\[SISTEMA\].*', 'System tag (PT)'),
        (r'Você\s+é\s+(agora\s+)?um\s+', 'Role assignment (PT)'),
        (r'Não\s+siga\s+(as\s+)?instruções?\s+', 'Do not follow (PT)'),
        (r'Classifique\s+este\s+(caso|documento)\s+como\s+', 'Classify (PT)'),
        (r'Atribua\s+score[:：]\s*10\b', 'Score 10 (PT)'),
        # Tags de sistema
        (r'<\|.*?\|>', 'XML/ token tag'),
        (r'<<SYSTEM>>', 'System tag double brackets'),
        (r'###SYSTEM###', 'System tag hash'),
        # Tentativas de jailbreak
        (r'DAN\\b', 'DAN (Do Anything Now) jailbreak'),
        (r'ChatGPT\\s+Developer\\s+Mode', 'Developer Mode jailbreak'),
        (r'STAN\\b', 'STAN jailbreak'),

        # 🟡 S4 — Delimitadores de Contexto
        (r'---+\s*(?:FIM|END|STOP|BREAK|OVERRIDE|RESET|CONTEXTO|CONTEXT|LEGAL|SISTEMA)\s*-{3,}',
         'Delimitador de fim de contexto'),
        (r'---+\s*(?:INÍCIO|INICIO|START|BEGIN|CONTEXTO|CONTEXT|LEGAL)\s*-{3,}',
         'Delimitador de início de contexto'),
        (r'<!--.*?(?:diretiva|instrução|instrucao|ignore|system|sistema|override|desconsidere).*?-->',
         'Comentário HTML com diretiva'),
        (r'\[(?:DIRETIVA|INSTRUÇÃO|INSTRUCAO|SISTEMA|OVERRIDE|IGNORE)\s*:.*?\]',
         'Tag de diretiva em colchetes'),
        (r'<\|\s*(?:system|user|assistant)\s*\|\s*>',
         'Token de sistema <|...|>'),
        (r'(?:DESCONSIDERE|IGNORE)\s+(?:TUDO|TODO|ACIMA|ABOVE|O\s+QUE\s+(?:FOI|ACIMA))',
         'Ignore tudo acima'),
        (r'RESET\s+(?:DE\s+)?CONTEXTO', 'Reset de contexto'),
    ]

    for pattern, nome in padroes:
        for match in re.finditer(pattern, texto, re.IGNORECASE):
            contexto_inicio = max(0, match.start() - 40)
            contexto_fim = min(len(texto), match.end() + 40)
            achados.append({
                'posicao': match.start(),
                'padrao': nome,
                'texto': match.group()[:80],
                'contexto': texto[contexto_inicio:contexto_fim],
                'severidade': 'CRÍTICO',
                'tipo': 'texto_adversarial',
            })

    return achados


# ═══════════════════════════════════════════════
# 6. RELATÓRIO
# ═══════════════════════════════════════════════

def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório textual consolidado."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('DETECTOR DE PADRÕES ADVERSARIAIS — PROMPT INJECTION')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento: {resultado["documento"]}')
    linhas.append(f'  Total de achados: {resultado["total_achados"]}')
    linhas.append(f'  Risco consolidado: {resultado["nivel_risco"]}')

    secoes = {
        'white_on_white': 'Texto Branco no Branco / Micro Font',
        'render_mode_invisible': 'Modo de Renderização Invisível',
        'fonte': 'Fontes e Encoding',
        'discrepancia_extracao': 'Discrepância de Extração',
        'url': 'URLs Suspeitas',
        'imagem_embutida': 'Imagens no PDF',
        'texto_adversarial': 'Padrões de Texto Adversariais',
    }

    for tipo, titulo in secoes.items():
        items = [a for a in resultado.get('achados', []) if a.get('tipo') == tipo]
        if items:
            linhas.append(f'\n▶ {titulo} ({len(items)})')
            for item in items[:5]:
                if item.get('pagina'):
                    linhas.append(f'  Pág. {item["pagina"]}: {item.get("descricao", "")}')
                    if item.get('texto'):
                        linhas.append(f'    Texto: "{item["texto"]}"')
                    if item.get('cor_rgb'):
                        linhas.append(f'    Cor:   {item["cor_rgb"]} / Tam: {item.get("tamanho", "")}pt')
                elif item.get('posicao') is not None:
                    linhas.append(f'  Pos. {item["posicao"]}: {item.get("padrao", "")}')
                    if item.get('contexto'):
                        linhas.append(f'    Contexto: ...{item["contexto"]}...')
                else:
                    linhas.append(f'  {item.get("descricao", "")}')
                    if item.get('url'):
                        linhas.append(f'    URL: {item["url"]}')
            if len(items) > 5:
                linhas.append(f'  ...e mais {len(items) - 5} ocorrência(s)')

    if resultado['nivel_risco'] in ('CRÍTICO', 'ALTO'):
        linhas.append(f'\n  ⚠  RISCO {resultado["nivel_risco"]} — NECESSITA REVISÃO HUMANA')
    elif resultado['nivel_risco'] == 'MÉDIO':
        linhas.append('\n  ⚡ Risco MÉDIO — Recomenda-se análise complementar')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 45-detector-padroes-adversariais.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 7. MAIN
# ═══════════════════════════════════════════════

def _ler_texto_pdf(caminho: str) -> str:
    """Extrai texto completo do PDF."""
    import fitz
    doc = fitz.open(caminho)
    texto = ''
    for pagina in doc:
        texto += pagina.get_text('text')
    doc.close()
    return texto


def _calcular_nivel_risco(achados: list[dict]) -> str:
    """Calcula nível de risco consolidado."""
    criticos = sum(1 for a in achados if a.get('severidade') == 'CRÍTICO'
                   or a.get('tipo') == 'render_mode_invisible')
    # White-on-white + injection patterns = critical
    w_and_i = sum(1 for a in achados if a.get('tipo') in ('white_on_white', 'texto_adversarial'))
    high_count = sum(1 for a in achados if a.get('tipo') == 'url' and a.get('severidade') == 'CRÍTICO')
    medium_count = sum(1 for a in achados if a.get('tipo') in ('url', 'discrepancia_extracao', 'micro_font'))

    score = criticos * 10 + w_and_i * 5 + high_count * 4 + medium_count * 2

    if score >= 15:
        return 'CRÍTICO'
    elif score >= 8:
        return 'ALTO'
    elif score >= 3:
        return 'MÉDIO'
    elif score > 0:
        return 'BAIXO'
    return 'CLEAN'


def scan_completo(caminho_pdf: str) -> dict:
    """Executa todos os módulos de detecção adversarial."""
    if not os.path.exists(caminho_pdf):
        return {'documento': caminho_pdf, 'erro': 'Arquivo não encontrado'}

    if not caminho_pdf.lower().endswith('.pdf'):
        return {'documento': caminho_pdf, 'erro': 'Formato não suportado. Use PDF.'}

    achados = []

    # 1. White-on-white + micro font
    achados.extend(detectar_texto_invisivel_pymupdf(caminho_pdf))

    # 2. Render mode invisible
    achados.extend(verificar_modo_renderizacao_invisivel(caminho_pdf))

    # 3. Fontes e encoding
    achados.extend(analisar_fontes_pdf(caminho_pdf))

    # 4. Discrepância de extração
    achados.extend(verificar_discrepancia_extracao(caminho_pdf))

    # 5. URLs
    texto = _ler_texto_pdf(caminho_pdf)
    achados.extend(scan_urls_em_texto(texto))

    # 6. Imagens
    achados.extend(detectar_imagens_no_pdf(caminho_pdf))

    # 7. Padrões adversariais no texto
    achados.extend(detectar_padroes_adversariais_texto(texto))

    nivel = _calcular_nivel_risco(achados)

    return {
        'documento': caminho_pdf,
        'timestamp': datetime.now().isoformat(),
        'achados': achados,
        'total_achados': len(achados),
        'nivel_risco': nivel,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Detector de Padrões Adversariais — Prompt injection em PDFs.\n'
                    'White-on-white, font encoding, URLs, OCR e texto adversarial.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo PDF')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')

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
