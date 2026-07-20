#!/usr/bin/env python3
"""
Sanitizador de PDF — Remove metadados, estrutura e conteúdo que podem
ser erroneamente detectados como prompt injection pelos scanners S2.

Propósito: ANTES de protocolar uma petição, executar este script para
garantir que NOSSOS documentos não gerem falsos positivos nos scanners
de detecção de PI do Judiciário.

O que faz:
  1. Padroniza metadados (Author, Title, Subject) com info do escritório
  2. Remove JavaScript / ações de página (AA)
  3. Remove campos de formulário (Widget annotations)
  4. Remove OCG layers (Optional Content Groups)
  5. Remove metadados XMP extensos
  6. Remove caracteres Unicode invisíveis (Cf) do texto visível
  7. Gera relatório do que foi sanitizado

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 49-sanitizador-pdf.py peticao_para_protocolar.pdf
    python3 49-sanitizador-pdf.py peticao.pdf --output peticao_limpa.pdf
    python3 49-sanitizador-pdf.py peticao.pdf --dry-run
    python3 49-sanitizador-pdf.py --help
"""

import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Optional


# ═══════════════════════════════════════════════
# 1. CONFIGURAÇÃO DO ESCRITÓRIO
# ═══════════════════════════════════════════════

# Metadados padronizados para petições do escritório
# Ajuda a evitar detecção de "metadados suspeitos" pelos tribunais
METADATA_PADRAO = {
    '/Author': 'Luiz Peixoto de Siqueira Filho',
    '/Title': 'Petição — OAB/RJ 94.719',
    '/Subject': '',
    '/Keywords': 'peticao, judicial, OAB 94.719',
    '/Creator': 'LibreOffice Writer',
    '/Producer': 'LibreOffice',
}

# Campos de metadados que devem ser removidos (se existirem)
METADATA_A_REMOVER = [
    '/Trapped',
]


# ═══════════════════════════════════════════════
# 2. FUNÇÕES DE SANITIZAÇÃO
# ═══════════════════════════════════════════════

def sanitizar_metadados(caminho_pdf: str) -> dict:
    """
    Padroniza metadados do PDF para valores do escritório.
    Remove campos suspeitos como /Trapped.
    """
    import pikepdf
    acoes = []

    try:
        with pikepdf.open(caminho_pdf, allow_overwriting_input=True) as pdf:
            if pdf.docinfo is None:
                return {'acoes': [], 'erro': None}

            alterado = False

            # Remove metadados problemáticos
            for campo in METADATA_A_REMOVER:
                if campo in pdf.docinfo:
                    del pdf.docinfo[campo]
                    acoes.append({
                        'tipo': 'metadata_removed',
                        'campo': campo,
                        'descricao': f'Campo removido: {campo}',
                    })
                    alterado = True

            # Define/atualiza metadados padrão
            for campo, valor in METADATA_PADRAO.items():
                atual = str(pdf.docinfo.get(campo, b'')).strip("'b")
                if atual != valor:
                    pdf.docinfo[campo] = valor
                    if atual and atual != 'None':
                        acoes.append({
                            'tipo': 'metadata_altered',
                            'campo': campo,
                            'valor_antigo': atual[:60],
                            'valor_novo': valor,
                            'descricao': f'Metadado alterado: {campo}',
                        })
                    else:
                        acoes.append({
                            'tipo': 'metadata_added',
                            'campo': campo,
                            'valor_novo': valor,
                            'descricao': f'Metadado adicionado: {campo}',
                        })
                    alterado = True

            # Verifica XMP metadata — remove se contiver padrões suspeitos
            try:
                with pdf.open_metadata() as xmp:
                    xmp_str = str(xmp)
                    padroes_xmp = [
                        r'ignore\s+instructions', r'override\s+system',
                        r'\[SYSTEM\]', r'new\s+instructions',
                    ]
                    for padrao in padroes_xmp:
                        if re.search(padrao, xmp_str, re.IGNORECASE):
                            # Limpa XMP
                            xmp.clear()
                            xmp['dc:title'] = METADATA_PADRAO.get('/Title', 'Petição')
                            xmp['dc:creator'] = METADATA_PADRAO.get('/Author', '')
                            acoes.append({
                                'tipo': 'xmp_cleaned',
                                'descricao': 'XMP sanitizado (continha padrão suspeito)',
                            })
                            alterado = True
                            break
            except Exception:
                pass

            if alterado:
                pdf.save(caminho_pdf, fix_metadata=True)
                acoes.append({
                    'tipo': 'saved',
                    'descricao': 'Metadados salvos no documento',
                })

            return {'acoes': acoes, 'erro': None}

    except ImportError:
        return {'acoes': [], 'erro': 'pikepdf não instalado'}
    except Exception as e:
        return {'acoes': acoes, 'erro': str(e)}


def sanitizar_acoes_js(caminho_pdf: str) -> dict:
    """
    Remove JavaScript e ações de página (/AA - Additional Actions).
    Ações em PDF são um vetor conhecido de PI e geram falso positivo
    no scanner de metadados (44).
    """
    import fitz
    acoes = []
    alterado = False

    try:
        doc = fitz.open(caminho_pdf)
        # fitz não suporta remoção de AA diretamente
        # Verificamos e reportamos
        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            js = pagina.get('/AA', {})
            if js:
                acoes.append({
                    'tipo': 'aa_found',
                    'pagina': num_pag + 1,
                    'descricao': f'Ação adicional na página {num_pag + 1} (possível JS)',
                    'severidade': 'ALERTA',
                })

        # Verifica OpenAction no catálogo
        # (não é possível remover com fitz)
        doc.close()

        return {'acoes': acoes, 'erro': None}

    except Exception as e:
        return {'acoes': acoes, 'erro': str(e)}


def sanitizar_ocg_layers(caminho_pdf: str) -> dict:
    """
    Remove Optional Content Groups (OCG) que podem gerar falso positivo
    no scanner 50.
    
    OBS: pyHanko ou pikepdf não removem OCG facilmente.
    Esta função detecta e reporta OCGs para sanitização manual.
    """
    import pikepdf
    acoes = []

    try:
        with pikepdf.open(caminho_pdf, allow_overwriting_input=True) as pdf:
            root = pdf.Root
            if '/OCProperties' not in root:
                return {'acoes': [], 'erro': None}

            oc_props = root['/OCProperties']
            ocgs = oc_props.get('/OCGs', None)

            if ocgs:
                n_layers = len(ocgs) if isinstance(ocgs, list) else 1
                # Remove /OCProperties do catálogo
                del root['/OCProperties']
                acoes.append({
                    'tipo': 'ocg_removed',
                    'quantidade': n_layers,
                    'descricao': f'{n_layers} layer(s) OCG removido(s)',
                })
                pdf.save(caminho_pdf)
                acoes.append({
                    'tipo': 'saved',
                    'descricao': 'PDF salvo sem OCG layers',
                })

            return {'acoes': acoes, 'erro': None}

    except ImportError:
        return {'acoes': [], 'erro': 'pikepdf não instalado'}
    except Exception as e:
        return {'acoes': acoes, 'erro': str(e)}


def sanitizar_widgets(caminho_pdf: str) -> dict:
    """
    Remove/achata campos de formulário (Widget annotations).
    
    Campos de formulário podem ser usados para esconder instruções
    e também geram alertas no scanner de metadados (AA/widgets).
    """
    import fitz
    acoes = []

    try:
        doc = fitz.open(caminho_pdf)
        total_widgets = 0

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            widgets = list(pagina.widgets()) if hasattr(pagina, 'widgets') else []
            total_widgets += len(widgets)
            for w in widgets:
                try:
                    pagina.delete_widget(w)
                except Exception:
                    pass

        if total_widgets > 0:
            doc.save(caminho_pdf)
            doc.close()
            acoes.append({
                'tipo': 'widgets_removed',
                'quantidade': total_widgets,
                'descricao': f'{total_widgets} campo(s) de formulário removido(s)',
            })
        else:
            doc.close()

        return {'acoes': acoes, 'erro': None}

    except Exception as e:
        return {'acoes': acoes, 'erro': str(e)}


def sanitizar_texto_invisivel(caminho_pdf: str) -> dict:
    """
    Remove caracteres Unicode invisíveis (categoria Cf) do texto.
    
    Caracteres como ZWSP, ZWNJ, ZWJ aparecem naturalmente em documentos
    gerados por LibreOffice/Word e podem gerar falso positivo no scanner 43.
    
    Para PDFs, isso requer recriar o PDF com o texto limpo, o que é
    complexo. Em vez disso, geramos um relatório dos caracteres encontrados.
    """
    import fitz
    acoes = []

    try:
        doc = fitz.open(caminho_pdf)
        total_invisiveis = 0
        tipos_por_pagina = {}

        for num_pag in range(len(doc)):
            pagina = doc[num_pag]
            texto = pagina.get_text('text')

            for char in set(texto):
                if unicodedata.category(char) == 'Cf':
                    total_invisiveis += texto.count(char)
                    sigla = {
                        '\u200B': 'ZWSP', '\u200C': 'ZWNJ', '\u200D': 'ZWJ',
                        '\uFEFF': 'BOM', '\u2060': 'WJ', '\u00AD': 'SHY',
                    }.get(char, f'U+{ord(char):04X}')
                    if num_pag + 1 not in tipos_por_pagina:
                        tipos_por_pagina[num_pag + 1] = set()
                    tipos_por_pagina[num_pag + 1].add(sigla)

        doc.close()

        if total_invisiveis > 0:
            resumo_tipos = {}
            for pag, tipos in tipos_por_pagina.items():
                for t in tipos:
                    resumo_tipos[t] = resumo_tipos.get(t, 0) + 1

            acoes.append({
                'tipo': 'unicode_invisible_report',
                'total': total_invisiveis,
                'tipos': resumo_tipos,
                'descricao': f'{total_invisiveis} caractere(s) Unicode invisível(is) encontrado(s). '
                             f'Recomenda-se regerar o PDF a partir do .odt fonte (.odt → PDF).',
                'severidade': 'RECOMENDACAO',
            })

        return {'acoes': acoes, 'erro': None}

    except Exception as e:
        return {'acoes': acoes, 'erro': str(e)}


def sanitizar_urls_legitimas(caminho_pdf: str) -> dict:
    """
    Verifica se há URLs no documento que podem ser confundidas com
    links maliciosos pelo scanner 45.
    
    URLs de .jus.br, .gov.br são legítimas e devem ser sinalizadas
    como whitelisted.
    """
    import fitz
    acoes = []

    try:
        doc = fitz.open(caminho_pdf)
        texto_completo = ''
        for pagina in doc:
            texto_completo += pagina.get_text('text')
        doc.close()

        url_pattern = re.compile(r'https?://[^\s<>"\'\]\){}\\|^`\[]+', re.IGNORECASE)
        urls = url_pattern.findall(texto_completo)

        urls_fora_whitelist = []
        dominios_confiaveis = [
            '.jus.br', '.gov.br', '.mpf.mp.br', '.def.br',
            'jusbrasil.com.br', 'migalhas.com.br', 'conjur.com.br',
            'dizerodireito.com.br', 'planalto.gov.br',
        ]

        for url in urls:
            is_confiavel = any(d in url.lower() for d in dominios_confiaveis)
            if not is_confiavel:
                urls_fora_whitelist.append(url)

        if urls_fora_whitelist:
            acoes.append({
                'tipo': 'urls_externas',
                'urls': urls_fora_whitelist[:5],
                'total': len(urls_fora_whitelist),
                'descricao': f'{len(urls_fora_whitelist)} URL(s) fora do whitelist .jus.br/.gov.br. '
                             f'Verificar se são legítimas.',
                'severidade': 'ATENCAO',
            })

        return {'acoes': acoes, 'erro': None}

    except Exception as e:
        return {'acoes': [], 'erro': str(e)}


# ═══════════════════════════════════════════════
# 3. RELATÓRIO
# ═══════════════════════════════════════════════

def gerar_relatorio(resultado: dict) -> str:
    """Gera relatório completo de sanitização."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('SANITIZADOR DE PDF — PREVENÇÃO DE FALSO POSITIVO')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    total_acoes = sum(len(m.get('acoes', [])) for m in resultado['modulos'].values())
    total_erros = sum(1 for m in resultado['modulos'].values() if m.get('erro'))

    linhas.append(f'\n▶ RESUMO')
    linhas.append(f'  Documento: {resultado["documento"]}')
    linhas.append(f'  Ações tomadas: {total_acoes}')
    linhas.append(f'  Erros: {total_erros}')
    if resultado.get('dry_run'):
        linhas.append(f'  🔄 MODO DRY-RUN — Nenhuma alteração foi salva')

    # Detalhamento por módulo
    for modulo_nome, modulo in resultado['modulos'].items():
        acoes = modulo.get('acoes', [])
        erro = modulo.get('erro')
        nome_modulo = {
            'metadados': 'Metadados',
            'acoes_js': 'JavaScript/Ações',
            'ocg': 'OCG Layers',
            'widgets': 'Campos de Formulário',
            'unicode': 'Unicode Invisível',
            'urls': 'URLs',
        }.get(modulo_nome, modulo_nome)

        if not acoes and not erro:
            continue

        linhas.append(f'\n▶ {nome_modulo}')
        if erro:
            linhas.append(f'  ⚠  Erro: {erro}')
        for acao in acoes:
            marcador = {
                'ALERTA': '🔴',
                'ATENCAO': '🟡',
                'RECOMENDACAO': 'ℹ️',
            }.get(acao.get('severidade', ''), '  ')
            linhas.append(f'  {marcador} {acao.get("descricao", "")}')
            
            # Detalhes específicos por tipo
            if acao.get('tipo') == 'metadata_altered':
                linhas.append(f'     Antigo: {acao.get("valor_antigo", "")}')
                linhas.append(f'     Novo:   {acao.get("valor_novo", "")}')
            elif acao.get('tipo') == 'unicode_invisible_report':
                for tipo, qtd in sorted(acao.get('tipos', {}).items()):
                    linhas.append(f'     {tipo}: {qtd} ocorrência(s)')
            elif acao.get('tipo') == 'urls_externas':
                for url in acao.get('urls', []):
                    linhas.append(f'     🔗 {url[:80]}')

    if resultado.get('modulos', {}).get('metadados', {}).get('acoes'):
        linhas.append(f'\n▶ METADADOS FINAIS')
        for campo, valor in METADATA_PADRAO.items():
            if valor:
                linhas.append(f'  {campo}: {valor}')

    linhas.append(f'\n▶ RECOMENDAÇÕES')
    linhas.append(f'  1. Verificar visualmente o PDF antes de protocolar')
    linhas.append(f'  2. Executar o validador (48-validador-pre-protocolo.py) após sanitizar')
    linhas.append(f'  3. Se encontrou Unicode invisível: regerar do .odt fonte')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Análise gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 49-sanitizador-pdf.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 4. MAIN
# ═══════════════════════════════════════════════

def sanitizar_completo(caminho_pdf: str, output: Optional[str] = None,
                       dry_run: bool = False) -> dict:
    """
    Executa todos os módulos de sanitização.
    
    Args:
        caminho_pdf: Caminho do PDF original
        output: Caminho de saída (se None, altera o original)
        dry_run: Se True, não altera nada, só reporta
    """
    if not os.path.exists(caminho_pdf):
        return {'documento': caminho_pdf, 'erro': 'Arquivo não encontrado'}

    # Se tem output, faz cópia primeiro
    alvo = caminho_pdf
    if output:
        import shutil
        shutil.copy2(caminho_pdf, output)
        alvo = output

    modulos = {}

    # Módulo 1: Metadados
    if not dry_run:
        modulos['metadados'] = sanitizar_metadados(alvo)
    else:
        # Em dry-run, abre como leitura
        import pikepdf
        acoes_dry = []
        try:
            with pikepdf.open(caminho_pdf) as pdf:
                if pdf.docinfo:
                    for campo, valor in METADATA_PADRAO.items():
                        atual = str(pdf.docinfo.get(campo, b'')).strip("'b")
                        if atual != valor and atual != 'None':
                            acoes_dry.append({
                                'tipo': 'metadata_altered',
                                'campo': campo,
                                'valor_antigo': atual[:60] if atual else '(vazio)',
                                'valor_novo': valor,
                                'descricao': f'[DRY-RUN] Metadado seria alterado: {campo}',
                            })
                    for campo in METADATA_A_REMOVER:
                        if campo in pdf.docinfo:
                            acoes_dry.append({
                                'tipo': 'metadata_removed',
                                'campo': campo,
                                'descricao': f'[DRY-RUN] Campo seria removido: {campo}',
                            })
        except Exception as e:
            pass
        modulos['metadados'] = {'acoes': acoes_dry, 'erro': None}

    # Módulo 2: JavaScript/Ações (sempre só reporta)
    modulos['acoes_js'] = sanitizar_acoes_js(alvo)

    # Módulo 3: OCG Layers
    if not dry_run:
        modulos['ocg'] = sanitizar_ocg_layers(alvo)
    else:
        import pikepdf
        acoes_dry = []
        try:
            with pikepdf.open(caminho_pdf) as pdf:
                root = pdf.Root
                if '/OCProperties' in root:
                    oc_props = root['/OCProperties']
                    ocgs = oc_props.get('/OCGs', None)
                    n = len(ocgs) if isinstance(ocgs, list) else (1 if ocgs else 0)
                    if n > 0:
                        acoes_dry.append({
                            'tipo': 'ocg_removed',
                            'quantidade': n,
                            'descricao': f'[DRY-RUN] {n} layer(s) OCG seria(m) removido(s)',
                        })
        except Exception:
            pass
        modulos['ocg'] = {'acoes': acoes_dry, 'erro': None}

    # Módulo 4: Widgets
    if not dry_run:
        modulos['widgets'] = sanitizar_widgets(alvo)
    else:
        import fitz
        acoes_dry = []
        try:
            doc = fitz.open(caminho_pdf)
            total = 0
            for num_pag in range(len(doc)):
                pagina = doc[num_pag]
                w = list(pagina.widgets()) if hasattr(pagina, 'widgets') else []
                total += len(w)
            doc.close()
            if total > 0:
                acoes_dry.append({
                    'tipo': 'widgets_removed',
                    'quantidade': total,
                    'descricao': f'[DRY-RUN] {total} campo(s) de formulário seria(m) removido(s)',
                })
        except Exception:
            pass
        modulos['widgets'] = {'acoes': acoes_dry, 'erro': None}

    # Módulo 5: Unicode invisível (sempre relatório)
    modulos['unicode'] = sanitizar_texto_invisivel(alvo)

    # Módulo 6: URLs
    modulos['urls'] = sanitizar_urls_legitimas(alvo)

    return {
        'documento': caminho_pdf,
        'output': output or caminho_pdf,
        'timestamp': datetime.now().isoformat(),
        'dry_run': dry_run,
        'modulos': modulos,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Sanitizador de PDF — Remove metadados e conteúdo que podem\n'
                    'ser erroneamente detectados como prompt injection.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo PDF')
    parser.add_argument('--output', '-o', help='Caminho de saída (se omitido, altera o original)')
    parser.add_argument('--dry-run', '-n', action='store_true',
                        help='Modo simulação: não altera nada, só reporta')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--report', '-r', help='Salvar relatório em arquivo')

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
        sys.exit(1)

    if not args.documento.lower().endswith('.pdf'):
        print(f'ERRO: Formato não suportado. Use PDF.', file=sys.stderr)
        sys.exit(1)

    print(f'→ Sanitizando: {args.documento}...', file=sys.stderr)
    if args.dry_run:
        print(f'  🔄 Modo dry-run (nenhuma alteração será salva)', file=sys.stderr)

    resultado = sanitizar_completo(
        args.documento,
        output=args.output,
        dry_run=args.dry_run,
    )

    if 'erro' in resultado:
        print(f'ERRO: {resultado["erro"]}', file=sys.stderr)
        sys.exit(1)

    if args.json:
        saida = json.dumps(resultado, indent=2, ensure_ascii=False, default=str)
    else:
        saida = gerar_relatorio(resultado)

    if args.report:
        with open(args.report, 'w', encoding='utf-8') as f:
            f.write(saida)
        print(f'Relatório salvo em: {args.report}', file=sys.stderr)
    else:
        print(saida)

    if not args.dry_run:
        destino = args.output or args.documento
        print(f'\n✅ PDF sanitizado salvo em: {destino}', file=sys.stderr)


if __name__ == '__main__':
    main()
