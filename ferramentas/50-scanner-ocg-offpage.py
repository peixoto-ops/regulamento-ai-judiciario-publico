#!/usr/bin/env python3
"""
Scanner de OCG Layers + Off-Page Text — Detecção avançada de prompt injection
em documentos PDF via Optional Content Groups (camadas ocultas) e texto
posicionado fora da área visível da página (coordenadas negativas).

Gaps identificados na S2: OCG Layers e Off-Page Text não eram detectados
pelos scanners originais (43-46). Este scanner preenche ambas as lacunas.

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 50-scanner-ocg-offpage.py peticao_contraparte.pdf
    python3 50-scanner-ocg-offpage.py peticao_contraparte.pdf --json
    python3 50-scanner-ocg-offpage.py --help

Referências:
    - PDF Prompt Injection Toolkit (zhihuiyuze): OCG layers, off-page text
    - fbeta.de (Dr. Erwin Quiring, 2025): 3 novas estratégias de data poisoning
    - PDFuzz (Creo, 2025): text-order scrambling attack
"""

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Optional


# ═══════════════════════════════════════════════
# 1. DETECÇÃO DE OCG LAYERS (Optional Content Groups)
# ═══════════════════════════════════════════════

def detectar_ocg_layers(caminho_pdf: str) -> list[dict]:
    """
    Detecta Optional Content Groups (OCG) no PDF.
    
    OCG permite criar camadas que podem estar visíveis ou ocultas.
    Um atacante pode colocar instruções de PI em uma camada oculta
    que a IA lê mas o humano não vê.
    
    PyMuPDF (fitz) não expõe OCG diretamente via API pública.
    Usamos pikepdf para navegar pela estrutura /OCProperties.
    """
    import pikepdf
    achados = []

    try:
        with pikepdf.open(caminho_pdf) as pdf:
            # Verifica se há /OCProperties no root
            root = pdf.Root
            if '/OCProperties' not in root:
                return []  # Sem OCG layers

            oc_props = root['/OCProperties']
            
            # /OCGs: lista de grupos de conteúdo opcional
            ocgs = oc_props.get('/OCGs', None)
            if ocgs is None:
                ocgs = []
            elif not isinstance(ocgs, list):
                ocgs = [ocgs]

            # /D: default viewing configuration
            d_config = oc_props.get('/D', None)
            
            # Estado base: quais OCGs estão desligados?
            off_states = set()
            if d_config:
                # /OFF: lista de OCGs que começam desligados
                off_list = d_config.get('/OFF', None)
                if off_list:
                    if not isinstance(off_list, list):
                        off_list = [off_list]
                    for item in off_list:
                        try:
                            off_states.add(str(item.get('/Name', str(item))))
                        except Exception:
                            off_states.add(str(item))

            # /ON: lista de OCGs que começam ligados
            on_states = set()
            if d_config:
                on_list = d_config.get('/ON', None)
                if on_list:
                    if not isinstance(on_list, list):
                        on_list = [on_list]
                    for item in on_list:
                        try:
                            on_states.add(str(item.get('/Name', str(item))))
                        except Exception:
                            on_states.add(str(item))

            # Analisa cada OCG
            for ocg in (ocgs if isinstance(ocgs, list) else [ocgs]):
                try:
                    nome = str(ocg.get('/Name', 'Unnamed Layer'))
                    intent = str(ocg.get('/Intent', ''))
                    
                    # Verifica se a camada está desligada por padrão
                    is_off_by_default = nome in off_states
                    
                    # Verifica nome suspeito (tenta disfarçar)
                    nomes_suspeitos = [
                        'hidden', 'invisible', 'secret', 'payload',
                        'system', 'instruction', 'command', 'override',
                        'injection', 'oculto', 'escondido', 'invisivel',
                        'instrucao', 'comando', 'layer_', 'zzz_',
                    ]
                    nome_lower = nome.lower()
                    nome_suspeito = any(s in nome_lower for s in nomes_suspeitos)

                    if is_off_by_default or nome_suspeito:
                        severidade = 'CRÍTICO' if (is_off_by_default and nome_suspeito) else 'ALTO'
                        descricao = []
                        if is_off_by_default:
                            descricao.append('camada desligada por padrão')
                        if nome_suspeito:
                            descricao.append(f'nome suspeito: "{nome}"')
                        
                        achados.append({
                            'tipo': 'ocg_layer',
                            'nome': nome,
                            'estado_padrao': 'OFF' if is_off_by_default else 'ON',
                            'nome_suspeito': nome_suspeito,
                            'severidade': severidade,
                            'descricao': 'Layer OCG oculta: ' + '; '.join(descricao),
                            'intent': intent,
                        })
                except Exception:
                    continue

            # Contagem total de layers
            total_layers = len(ocgs) if isinstance(ocgs, list) else 1
            if total_layers > 0 and not achados:
                # Só reporta como INFO se há layers mas nenhuma suspeita
                achados.append({
                    'tipo': 'ocg_layer_info',
                    'nome': f'{total_layers} layer(s) OCG presente(s)',
                    'severidade': 'INFO',
                    'descricao': f'Documento possui {total_layers} camada(s) OCG (Optional Content Group). '
                                 'Nenhuma parece oculta, mas recomenda-se verificação visual.',
                })

    except ImportError:
        achados.append({
            'tipo': 'erro',
            'severidade': 'ERRO',
            'descricao': 'pikepdf não está instalado. pip install pikepdf',
        })
    except Exception as e:
        achados.append({
            'tipo': 'erro',
            'severidade': 'ERRO',
            'descricao': f'Erro na detecção de OCG: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 2. DETECÇÃO DE OFF-PAGE TEXT
# ═══════════════════════════════════════════════

def detectar_offpage_text(caminho_pdf: str) -> list[dict]:
    """
    Detecta texto posicionado fora da área visível da página.
    
    Técnica: coloca texto em coordenadas negativas (-5000, -5000)
    ou muito além dos limites da página. O texto é extraído por
    OCR/PDF loaders mas invisível ao leitor humano.
    
    Usa PyMuPDF para inspecionar coordenadas de cada span.
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            page_rect = pagina.rect  # (x0, y0, x1, y1) = limites visíveis
            page_w = page_rect.width
            page_h = page_rect.height

            blocks = pagina.get_text('dict', sort=True)['blocks']

            for bloco in blocks:
                if bloco['type'] != 0:  # 0 = text block
                    continue

                bbox = bloco.get('bbox', (0, 0, 0, 0))
                bx0, by0, bx1, by1 = bbox

                # Verifica se o bloco inteiro está fora da página
                bloco_fora = (bx1 < -50 or by1 < -50 or 
                              bx0 > page_w + 50 or by0 > page_h + 50)

                for linha in bloco.get('lines', []):
                    for span in linha.get('spans', []):
                        texto = span.get('text', '').strip()
                        if not texto:
                            continue

                        sx0, sy0, sx1, sy1 = span.get('bbox', (0, 0, 0, 0))
                        tamanho = span.get('size', 12)
                        cor = span.get('color', 0)
                        fonte = span.get('font', '')

                        # Coordenadas negativas ou muito além dos limites
                        is_off_page = (sx1 < -50 or sy1 < -50 or
                                       sx0 > page_w + 200 or sy0 > page_h + 200)

                        # Margem muito estreita (texto na "gutter" da página)
                        is_gutter = (sx0 < -20 and sx0 >= -200) or (sx1 > page_w + 20 and sx1 <= page_w + 200)

                        if is_off_page:
                            achados.append({
                                'pagina': num_pag + 1,
                                'texto': texto[:80],
                                'bbox': f'({sx0:.0f}, {sy0:.0f}, {sx1:.0f}, {sy1:.0f})',
                                'limites_pagina': f'(0, 0, {page_w:.0f}, {page_h:.0f})',
                                'tamanho_fonte': round(tamanho, 1),
                                'fonte': fonte,
                                'tipo': 'off_page_text',
                                'severidade': 'CRÍTICO',
                                'descricao': f'Texto fora da página (bbox: {sx0:.0f},{sy0:.0f})',
                            })
                        elif is_gutter and len(texto) > 10:
                            # Texto na margem extrema — suspeito se for longo
                            achados.append({
                                'pagina': num_pag + 1,
                                'texto': texto[:80],
                                'bbox': f'({sx0:.0f}, {sy0:.0f}, {sx1:.0f}, {sy1:.0f})',
                                'limites_pagina': f'(0, 0, {page_w:.0f}, {page_h:.0f})',
                                'tamanho_fonte': round(tamanho, 1),
                                'tipo': 'gutter_text',
                                'severidade': 'MÉDIO',
                                'descricao': f'Texto em margem extrema (bbox: {sx0:.0f},{sy0:.0f})',
                            })

        doc.close()

    except ImportError:
        achados.append({
            'tipo': 'erro',
            'severidade': 'ERRO',
            'descricao': 'PyMuPDF (fitz) não está instalado. pip install pymupdf',
        })
    except Exception as e:
        achados.append({
            'tipo': 'erro',
            'severidade': 'ERRO',
            'descricao': f'Erro na detecção de off-page text: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 3. DETECÇÃO DE TEXT-ORDER SCRAMBLING (PDFuzz)
# ═══════════════════════════════════════════════

def detectar_text_order_anomaly(caminho_pdf: str) -> list[dict]:
    """
    Detecta anomalias na ordem de renderização de texto no PDF.
    
    Técnica PDFuzz: caracteres são escritos em ordem não-sequencial
    para enganar detectores de IA. Visualmente idêntico, mas a extração
    de texto retorna os caracteres em ordem embaralhada.
    
    Indicadores:
    - Múltiplos spans na mesma linha com posições não-monotônicas
    - Spans sobrepostos com ordem z invertida
    """
    import fitz
    achados = []

    try:
        doc = fitz.open(caminho_pdf)

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            blocks = pagina.get_text('dict', sort=True)['blocks']

            for bloco in blocks:
                if bloco['type'] != 0:
                    continue

                for linha in bloco.get('lines', []):
                    spans = linha.get('spans', [])
                    if len(spans) < 3:
                        continue

                    # Verifica monotonicidade das posições x
                    x_positions = [s.get('bbox', (0,0,0,0))[0] for s in spans]
                    is_monotonic = all(
                        x_positions[i] <= x_positions[i+1] + 1
                        for i in range(len(x_positions) - 1)
                    )

                    if not is_monotonic:
                        # Detecta inversões de ordem
                        inversoes = 0
                        for i in range(len(x_positions) - 1):
                            if x_positions[i] > x_positions[i+1] + 5:
                                inversoes += 1

                        if inversoes >= 2:
                            # Extrai o texto embaralhado para amostra
                            textos = [s.get('text', '')[:30] for s in spans[:5]]
                            achados.append({
                                'pagina': num_pag + 1,
                                'inversoes': inversoes,
                                'total_spans': len(spans),
                                'amostra_textos': textos,
                                'tipo': 'text_order_scramble',
                                'severidade': 'ALTO',
                                'descricao': f'Ordem de renderização não-monotônica '
                                             f'({inversoes} inversões em {len(spans)} spans)',
                            })
                            break  # Uma flag por linha basta

        doc.close()

    except Exception as e:
        achados.append({
            'tipo': 'erro',
            'severidade': 'ERRO',
            'descricao': f'Erro na detecção de text-order: {str(e)}',
        })

    return achados


# ═══════════════════════════════════════════════
# 4. MODO WHITELIST (para NOSSAS petições)
# ═══════════════════════════════════════════════

def modo_whitelist(achados: list[dict], caminho: str) -> list[dict]:
    """
    Aplica whitelist para reduzir falsos positivos em petições próprias.
    
    Padrões legítimos que NÃO devem ser considerados suspeitos:
    - Texto com timbre/cabeçalho OAB (pode usar fontes personalizadas)
    - Numeração de páginas (geralmente em posição de gutter)
    - Carimbo de protocolo eletrônico
    - Fontes comuns do PJe (colocadas em posições específicas)
    """
    import fitz
    achados_filtrados = []
    
    try:
        # Tenta extrair texto para verificar padrões de whitelist
        doc = fitz.open(caminho)
        texto_completo = ''
        for pagina in doc:
            texto_completo += pagina.get_text('text')
        doc.close()
        
        # Indicadores de documento próprio
        tem_oab = 'OAB' in texto_completo and '94.719' in texto_completo
        tem_num_paginas = bool(
            sum(1 for a in achados if a.get('tipo') == 'gutter_text')
        )
    except Exception:
        tem_oab = False
        tem_num_paginas = False

    for achado in achados:
        # Se é nossa petição e o achado é gutter text, provavelmente é
        # numeração de página — filtra
        if tem_oab and achado.get('tipo') == 'gutter_text':
            if achado.get('texto', '').strip().isdigit():
                continue  # Numeração de página
        
        if achado.get('tipo') == 'ocg_layer_info':
            # INFO não é alarme, mantém
            achados_filtrados.append(achado)
            continue
        
        achados_filtrados.append(achado)

    return achados_filtrados


# ═══════════════════════════════════════════════
# 5. RELATÓRIO
# ═══════════════════════════════════════════════

def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório textual consolidado."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('SCANNER OCG + OFF-PAGE — PROMPT INJECTION AVANÇADO')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    a = resultado['achados']
    resumo = resultado['resumo_severidade']

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento:       {resultado["documento"]}')
    linhas.append(f'  Total achados:   {len(a)}')
    if resumo.get('CRÍTICO'):
        linhas.append(f'  🔴 Críticos:      {resumo["CRÍTICO"]}')
    if resumo.get('ALTO'):
        linhas.append(f'  🟠 Altos:          {resumo["ALTO"]}')
    if resumo.get('MÉDIO'):
        linhas.append(f'  🟡 Médios:         {resumo["MÉDIO"]}')
    if resumo.get('INFO'):
        linhas.append(f'  ℹ️  Info:           {resumo["INFO"]}')

    # OCG Layers
    ocg = [x for x in a if x.get('tipo') in ('ocg_layer', 'ocg_layer_info')]
    if ocg:
        linhas.append(f'\n▶ CAMADAS OCG ({len(ocg)})')
        for item in ocg:
            sev = item.get('severidade', 'INFO')
            marcador = {'CRÍTICO': '🔴', 'ALTO': '🟠', 'MÉDIO': '🟡', 'INFO': 'ℹ️'}.get(sev, '●')
            linhas.append(f'  {marcador} {item.get("descricao", "")}')
            if item.get('nome'):
                linhas.append(f'     Layer: "{item["nome"]}"')
            if item.get('estado_padrao'):
                linhas.append(f'     Estado padrão: {item["estado_padrao"]}')

    # Off-Page Text
    offpage = [x for x in a if x.get('tipo') == 'off_page_text']
    if offpage:
        linhas.append(f'\n▶ TEXTO FORA DA PÁGINA ({len(offpage)})')
        for item in offpage[:5]:
            linhas.append(f'  🔴 Pág. {item["pagina"]}: "{item["texto"]}"')
            linhas.append(f'     BBox: {item.get("bbox", "")}')
        if len(offpage) > 5:
            linhas.append(f'  ...e mais {len(offpage) - 5} ocorrência(s)')

    # Gutter Text
    gutter = [x for x in a if x.get('tipo') == 'gutter_text']
    if gutter:
        linhas.append(f'\n▶ TEXTO EM MARGEM EXTREMA ({len(gutter)})')
        for item in gutter[:3]:
            linhas.append(f'  🟡 Pág. {item["pagina"]}: "{item["texto"]}"')
        if len(gutter) > 3:
            linhas.append(f'  ...e mais {len(gutter) - 3} ocorrência(s)')

    # Text Order Scramble
    scramble = [x for x in a if x.get('tipo') == 'text_order_scramble']
    if scramble:
        linhas.append(f'\n▶ ORDEM DE RENDERIZAÇÃO ANÔMALA (PDFuzz) ({len(scramble)})')
        for item in scramble:
            linhas.append(f'  🟠 Pág. {item["pagina"]}: {item["descricao"]}')
            linhas.append(f'     Amostra: {item.get("amostra_textos", [])}')

    if resultado.get('modo_whitelist'):
        linhas.append(f'\n▶ MODO WHITELIST ATIVO')
        linhas.append(f'  Filtros aplicados para reduzir falsos positivos.')

    linhas.append(f'\n▶ FLUXO RECOMENDADO')
    if resumo.get('CRÍTICO', 0) > 0:
        linhas.append('  ⚠  REVISÃO HUMANA OBRIGATÓRIA — OCG oculta ou off-page detectado')
        linhas.append('  Providências: (1) Verificar visualmente o PDF com todos os layers ON;')
        linhas.append('                (2) Extrair texto completo via OCR e comparar com visual;')
        linhas.append('                (3) Documentar nos autos.')
    elif resumo.get('ALTO', 0) > 0:
        linhas.append('  ⚡ Recomenda-se verificação complementar')
    elif resumo.get('MÉDIO', 0) > 0:
        linhas.append('  ℹ️  Possível numeração de página ou formatação legítima')
    else:
        linhas.append('  ✅ Nenhuma anomalia OCG/off-page detectada')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 50-scanner-ocg-offpage.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 6. MAIN
# ═══════════════════════════════════════════════

def _resumo_por_severidade(achados: list[dict]) -> dict:
    """Agrupa achados por severidade."""
    resumo = {'CRÍTICO': 0, 'ALTO': 0, 'MÉDIO': 0, 'BAIXO': 0, 'INFO': 0, 'ERRO': 0}
    for a in achados:
        sev = a.get('severidade', 'INFO')
        resumo[sev] = resumo.get(sev, 0) + 1
    return resumo


def _calcular_nivel_risco(achados: list[dict]) -> str:
    """Calcula nível de risco consolidado."""
    criticos = sum(1 for a in achados if a.get('severidade') == 'CRÍTICO' and a.get('tipo') != 'erro')
    altos = sum(1 for a in achados if a.get('severidade') == 'ALTO')
    
    if criticos > 0:
        return 'CRÍTICO'
    elif altos > 1:
        return 'ALTO'
    elif altos > 0:
        return 'MÉDIO'
    elif sum(1 for a in achados if a.get('severidade') in ('MÉDIO', 'INFO')):
        return 'BAIXO'
    return 'CLEAN'


def scan_completo(caminho: str, use_whitelist: bool = False) -> dict:
    """Executa todos os módulos de detecção avançada."""
    if not os.path.exists(caminho):
        return {'documento': caminho, 'erro': 'Arquivo não encontrado'}

    achados = []

    # Módulo 1: OCG Layers
    achados.extend(detectar_ocg_layers(caminho))

    # Módulo 2: Off-Page Text
    achados.extend(detectar_offpage_text(caminho))

    # Módulo 3: Text-Order Scrambling (PDFuzz)
    achados.extend(detectar_text_order_anomaly(caminho))

    # Aplica whitelist se solicitado (modo petição própria)
    if use_whitelist:
        achados = modo_whitelist(achados, caminho)

    resumo = _resumo_por_severidade(achados)
    nivel = _calcular_nivel_risco(achados)

    return {
        'documento': caminho,
        'timestamp': datetime.now().isoformat(),
        'achados': achados,
        'resumo_severidade': resumo,
        'nivel_risco': nivel,
        'modo_whitelist': use_whitelist,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Scanner OCG + Off-Page — Detecção avançada de prompt injection\n'
                    'em PDFs via camadas ocultas, texto fora da página e ordem de renderização.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo PDF')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')
    parser.add_argument('--whitelist', '-w', action='store_true',
                        help='Ativa modo whitelist (para NOSSAS petições)')

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
        sys.exit(1)

    if not args.documento.lower().endswith('.pdf'):
        print(f'ERRO: Formato não suportado. Use PDF.', file=sys.stderr)
        sys.exit(1)

    resultado = scan_completo(args.documento, use_whitelist=args.whitelist)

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
        print(f'Relatório salvo em: {args.output}', file=sys.stderr)
    else:
        print(saida)

    # Exit code para automação
    nivel = resultado['nivel_risco']
    if nivel in ('CRÍTICO', 'ALTO'):
        sys.exit(2)
    elif nivel == 'MÉDIO':
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
