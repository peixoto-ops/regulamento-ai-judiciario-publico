#!/usr/bin/env python3
"""
Scanner PI Pipeline — Orquestrador completo de detecção de prompt injection.

Consolida:
  - 43-scanner-unicode-invisivel.py  → caracteres Unicode ocultos
  - 44-analisador-metadados-pdf.py   → metadados PDF adversariais
  - 45-detector-padroes-adversariais.py → white-on-white, fonts, URLs, texto adversarial
  - 47-pipeline-forense-ia.py        → análise forense de IA em decisões

Res. CNJ 615/2025 + Manifestação CNIAJ 1/2026 + Proseg-IA
Uso prático: Luiz Peixoto (OAB/RJ 94.719)

Uso:
    python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf
    python3 46-scanner-pi-pipeline.py peticao_contraparte.pdf --quick
    python3 46-scanner-pi-pipeline.py decisao_judicial.pdf --forensic-only
    python3 46-scanner-pi-pipeline.py --help
"""

import argparse
import json
import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path


# ═══════════════════════════════════════════════
# 1. PASTA DE FERRAMENTAS
# ═══════════════════════════════════════════════

TOOLS_DIR = Path(__file__).parent.resolve()

SCANNERS = {
    'unicode': {
        'script': '43-scanner-unicode-invisivel.py',
        'peso': 0.20,
        'descricao': 'Caracteres Unicode invisíveis (ZWSP, ZWNJ, Tags, bidi)',
    },
    'metadados': {
        'script': '44-analisador-metadados-pdf.py',
        'peso': 0.20,
        'descricao': 'Metadados PDF adversariais (DocumentInfo, XMP)',
    },
    'adversarial': {
        'script': '45-detector-padroes-adversariais.py',
        'peso': 0.25,
        'descricao': 'White-on-white, font encoding, URLs, texto adversarial',
    },
    'forense': {
        'script': '47-pipeline-forense-ia.py',
        'peso': 0.15,
        'descricao': 'Análise forense de IA em decisões (similaridade, burstiness)',
    },
    'ocg_offpage': {
        'script': '50-scanner-ocg-offpage.py',
        'peso': 0.20,
        'descricao': 'OCG Layers + Off-Page Text (S3)',
    },
    's4_homoglifos': {
        'script': '51-scanner-homoglifos-fragmentacao.py',
        'peso': 0.20,
        'descricao': 'Homóglifos + Fragmentação + Delimitadores (S4)',
    },
}


# ═══════════════════════════════════════════════
# 2. EXECUÇÃO DOS SCANNERS
# ═══════════════════════════════════════════════

def _executar_scanner(script: str, documento: str, use_json: bool = True) -> dict:
    """
    Executa um scanner via subprocess e retorna seu resultado como dict.
    """
    script_path = TOOLS_DIR / script
    if not script_path.exists():
        return {
            'script': script,
            'erro': f'Script não encontrado: {script_path}',
            'exit_code': -1,
        }

    cmd = [sys.executable, str(script_path), documento]
    if use_json:
        cmd.append('--json')

    try:
        resultado = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except subprocess.TimeoutExpired:
        return {
            'script': script,
            'erro': 'Timeout de 120s excedido',
            'exit_code': -1,
        }
    except Exception as e:
        return {
            'script': script,
            'erro': str(e),
            'exit_code': -1,
        }

    if resultado.returncode != 0 and not resultado.stdout.strip():
        return {
            'script': script,
            'erro': resultado.stderr[:300] if resultado.stderr else f'Exit code: {resultado.returncode}',
            'exit_code': resultado.returncode,
        }

    # Tenta parsear JSON
    if use_json:
        try:
            dados = json.loads(resultado.stdout)
            dados['script'] = script
            dados['exit_code'] = resultado.returncode
            dados['stderr'] = resultado.stderr[:200] if resultado.stderr else ''
            return dados
        except json.JSONDecodeError:
            pass

    # Fallback: retorna texto
    return {
        'script': script,
        'saida_texto': resultado.stdout[:2000],
        'exit_code': resultado.returncode,
        'stderr': resultado.stderr[:200] if resultado.stderr else '',
    }


# ═══════════════════════════════════════════════
# 3. CONSOLIDAÇÃO DE RISCO
# ═══════════════════════════════════════════════

def _extrair_severidade(resultado: dict, scanner: str) -> str:
    """Extrai severidade consolidada de cada scanner."""
    if 'erro' in resultado:
        return 'ERRO'

    if scanner in ('unicode',):
        return resultado.get('concentracao', {}).get('severidade', 'CLEAN')

    if scanner in ('metadados',):
        return resultado.get('nivel_risco', 'CLEAN')

    if scanner in ('adversarial',):
        return resultado.get('nivel_risco', 'CLEAN')

    if scanner == 'forense':
        # Pipeline forense retorna score 0-10
        classificacao = resultado.get('classificacao', {})
        score = classificacao.get('score_ia', 0)
        if score >= 7:
            return 'CRÍTICO'
        elif score >= 4:
            return 'ALTO'
        elif score > 0:
            return 'MÉDIO'
        return 'CLEAN'

    if scanner == 'ocg_offpage':
        nivel = resultado.get('nivel_risco', 'CLEAN')
        # Se modo whitelist está ativo, rebaixa um nível
        if resultado.get('modo_whitelist') and nivel == 'MÉDIO':
            return 'BAIXO'
        return nivel

    if scanner == 's4_homoglifos':
        return resultado.get('nivel_risco', 'CLEAN')

    return 'DESCONHECIDO'


def _nivel_para_score(nivel: str) -> int:
    """Converte nível de severidade para score numérico."""
    return {
        'CRÍTICO': 10,
        'ALTO': 5,
        'MÉDIO': 2,
        'BAIXO': 1,
        'CLEAN': 0,
        'INFO': 0,
        'ERRO': 0,
        'DESCONHECIDO': 0,
    }.get(nivel, 0)


def _consolidar_risco(resultados: dict, pesos: dict) -> dict:
    """
    Consolida risco de todos os scanners usando pesos configurados.
    Segue ADR-003: abordagem multicritério com pesos.
    """
    scores = {}
    niveis = {}
    erros = []

    for nome, scanner_info in pesos.items():
        resultado = resultados.get(nome, {})
        if 'erro' in resultado:
            erros.append(f'{nome}: {resultado["erro"]}')
            continue

        severidade = _extrair_severidade(resultado, nome)
        niveis[nome] = severidade
        scores[nome] = _nivel_para_score(severidade) * scanner_info['peso']

    score_ponderado = sum(scores.values()) / max(
        sum(
            s['peso']
            for n, s in pesos.items()
            if n in resultados and 'erro' not in resultados[n]
        ),
        0.01,
    )
    
    # Normaliza para 0-10
    score_ponderado = min(10, max(0, round(score_ponderado, 2)))

    # Determina nível consolidado
    if score_ponderado >= 7:
        nivel_consolidado = 'CRÍTICO'
    elif score_ponderado >= 4:
        nivel_consolidado = 'ALTO'
    elif score_ponderado >= 1.5:
        nivel_consolidado = 'MÉDIO'
    elif score_ponderado > 0:
        nivel_consolidado = 'BAIXO'
    else:
        nivel_consolidado = 'CLEAN'

    # Regra ADR-003: necessidade de 2/3 para confirmação (modificada para pesos)
    # Se só 1 scanner alarmou, rebaixa um nível
    scanners_alertando = sum(1 for n, s in niveis.items() if s in ('CRÍTICO', 'ALTO'))
    if scanners_alertando == 1 and nivel_consolidado in ('CRÍTICO',):
        nivel_consolidado = 'ALTO'  # Rebaixa: precisa de 2 scanners para confirmar crítico
    elif scanners_alertando == 0 and nivel_consolidado != 'CLEAN':
        nivel_consolidado = 'BAIXO'

    return {
        'score_ponderado': score_ponderado,
        'nivel_consolidado': nivel_consolidado,
        'niveis_individuais': niveis,
        'scores_individuais': scores,
        'scanners_alertando': scanners_alertando,
        'erros': erros,
    }


# ═══════════════════════════════════════════════
# 4. RELATÓRIO CONSOLIDADO
# ═══════════════════════════════════════════════

def gerar_relatorio(resultado: dict) -> str:
    """Gera relatório textual consolidado."""
    linhas = []
    linhas.append('=' * 70)
    linhas.append('SCANNER PI PIPELINE — DETECÇÃO DE PROMPT INJECTION')
    linhas.append('Res. CNJ 615/2025 · CNIAJ 1/2026 · Proseg-IA')
    linhas.append('=' * 70)

    risco = resultado.get('risco_consolidado', {})
    linhas.append(f'\n▶ RESUMO EXECUTIVO')
    linhas.append(f'  Documento:        {resultado["documento"]}')
    linhas.append(f'  Data/Hora:        {resultado["timestamp"]}')
    linhas.append(f'  Scanners ativos:  {resultado["scanners_executados"]}')
    linhas.append(f'  Risco consolidado: {risco.get("nivel_consolidado", "N/A")}')

    if risco.get('nivel_consolidado') == 'CRÍTICO':
        linhas.append('\n  ⚠  RISCO CRÍTICO — MÚLTIPLAS TÉCNICAS DE INJEÇÃO DETECTADAS')
        linhas.append('  Providências: (1) Não submeter documento à IA sem sanitização;')
        linhas.append('                (2) Impugnar nos autos (art. 80 CPC + art. 347 CP);')
        linhas.append('                (3) Oficiar OAB e CNIAJ.')
    elif risco.get('nivel_consolidado') == 'ALTO':
        linhas.append('\n  ⚠  RISCO ALTO — Provável tentativa de prompt injection')
        linhas.append('  Recomendação: Análise humana completa antes de qualquer ação.')
    elif risco.get('nivel_consolidado') == 'MÉDIO':
        linhas.append('\n  ⚡ RISCO MÉDIO — Indicadores isolados encontrados')
        linhas.append('  Recomendação: Verificar itens sinalizados e decidir por impugnação.')
    elif risco.get('nivel_consolidado') == 'BAIXO':
        linhas.append('\n  ℹ  RISCO BAIXO — Pequenas anomalias detectadas')
        linhas.append('  Recomendação: Provável falso positivo (formatação Word/LibreOffice).')

    # Score por scanner
    niveis = risco.get('niveis_individuais', {})
    scores = risco.get('scores_individuais', {})
    if niveis:
        linhas.append(f'\n▶ SCORE POR SCANNER')
        for nome, scanner_info in SCANNERS.items():
            nivel = niveis.get(nome, 'N/A')
            score = scores.get(nome, 0)
            marcador = {
                'CRÍTICO': '🔴', 'ALTO': '🟠', 'MÉDIO': '🟡',
                'BAIXO': '🔵', 'CLEAN': '✅', 'ERRO': '❌',
            }.get(nivel, '❔')
            linhas.append(f'  {marcador} {scanner_info["descricao"]:<50} {nivel:>10} ({score:.2f})')

    # Detalhes por scanner
    linhas.append(f'\n▶ DETALHAMENTO POR SCANNER')

    for nome, scanner_info in SCANNERS.items():
        raw = resultado.get('scanners', {}).get(nome, {})
        if 'erro' in raw:
            linhas.append(f'\n  ❌ {scanner_info["descricao"]}')
            linhas.append(f'     ERRO: {raw["erro"]}')
            continue

        # Unicode scanner
        if nome == 'unicode':
            achados = raw.get('achados', [])
            injecoes = raw.get('injecoes', [])
            conc = raw.get('concentracao', {})
            linhas.append(f'\n  🔤 {scanner_info["descricao"]}')
            if conc.get('severidade', 'CLEAN') != 'CLEAN':
                linhas.append(f'     Caracteres ocultos: {conc.get("total", 0)}')
                linhas.append(f'     Densidade: {conc.get("densidade", 0):.4f}%')
                linhas.append(f'     Padrões de injeção: {len(injecoes)}')
                if injecoes:
                    for inj in injecoes[:3]:
                        linhas.append(f'     → "{inj.get("padrao", "")[:60]}"')
            else:
                linhas.append('     ✅ Nenhum caractere Unicode oculto detectado')

        # Metadata scanner
        elif nome == 'metadados':
            achados = raw.get('achados', [])
            nivel = raw.get('nivel_risco', 'CLEAN')
            linhas.append(f'\n  📋 {scanner_info["descricao"]}')
            if nivel != 'CLEAN':
                criticos = [a for a in achados if a.get('severidade') == 'CRÍTICO']
                for item in criticos[:3]:
                    linhas.append(f'     🔴 {item.get("campo", "")}: {item.get("descricao", "")}')
            else:
                linhas.append('     ✅ Nenhum metadado suspeito encontrado')

        # Adversarial scanner
        elif nome == 'adversarial':
            achados = raw.get('achados', [])
            nivel = raw.get('nivel_risco', 'CLEAN')
            linhas.append(f'\n  🛡️ {scanner_info["descricao"]}')
            if nivel != 'CLEAN':
                white = [a for a in achados if a.get('tipo') == 'white_on_white']
                text_adv = [a for a in achados if a.get('tipo') == 'texto_adversarial']
                urls = [a for a in achados if a.get('tipo') == 'url']
                if white:
                    linhas.append(f'     Texto branco no branco: {len(white)} ocorrência(s)')
                if text_adv:
                    linhas.append(f'     Padrões adversariais: {len(text_adv)} ocorrência(s)')
                    for t in text_adv[:3]:
                        linhas.append(f'     → {t.get("padrao", "")}')
                if urls:
                    linhas.append(f'     URLs suspeitas: {len(urls)}')
            else:
                linhas.append('     ✅ Nenhum padrão adversarial detectado')

        # Forensic scanner
        elif nome == 'forense':
            cls = raw.get('classificacao', {})
            b = raw.get('burstiness', {})
            linhas.append(f'\n  🔬 {scanner_info["descricao"]}')
            if cls:
                score_f = cls.get('score_ia', 0)
                nivel_f = cls.get('nivel_suspeicao', 'N/A')
                linhas.append(f'     Score de IA: {score_f}/10 ({nivel_f})')
                if cls.get('evidencias'):
                    for e in cls['evidencias'][:3]:
                        linhas.append(f'     → {e}')
            else:
                linhas.append('     ℹ  Análise forense não aplicada (não é decisão judicial)')

        # OCG + Off-Page scanner
        elif nome == 'ocg_offpage':
            achados = raw.get('achados', [])
            nivel = raw.get('nivel_risco', 'CLEAN')
            linhas.append(f'\n  🗺️ {scanner_info["descricao"]}')
            if nivel != 'CLEAN':
                ocg_layers = [a for a in achados if a.get('tipo') == 'ocg_layer']
                offpage = [a for a in achados if a.get('tipo') == 'off_page_text']
                gutter = [a for a in achados if a.get('tipo') == 'gutter_text']
                scramble = [a for a in achados if a.get('tipo') == 'text_order_scramble']
                if ocg_layers:
                    for layer in ocg_layers[:2]:
                        linhas.append(f'     🗂️ {layer.get("descricao", "")}')
                if offpage:
                    for off in offpage[:2]:
                        linhas.append(f'     📍 Off-page: "{off.get("texto", "")[:50]}"')
                if gutter:
                    linhas.append(f'     📄 Texto em margem: {len(gutter)} ocorrência(s)')
                if scramble:
                    linhas.append(f'     🔀 Ordem de renderização anômala: {len(scramble)} ocorrência(s)')
            else:
                linhas.append('     ✅ Nenhuma anomalia OCG/off-page detectada')

        # S4 Homoglifos + Fragmentação + Delimitadores
        elif nome == 's4_homoglifos':
            achados = raw.get('achados', [])
            nivel = raw.get('nivel_risco', 'CLEAN')
            linhas.append(f'\n  🔤 {scanner_info["descricao"]}')
            if nivel != 'CLEAN':
                homos = [a for a in achados if a.get('tipo') == 'homoglifo']
                frags = [a for a in achados if a.get('tipo') in ('fragmentacao_espacada', 'fragmentacao_cross_page', 'fragmentacao_entre_paginas')]
                delims = [a for a in achados if a.get('tipo') == 'delimitador_contexto']
                if homos:
                    for h in homos[:2]:
                        linhas.append(f'     🔴 Homóglifos pág.{h.get("pagina","?")}: {h.get("descricao","")}')
                if frags:
                    for f in frags[:2]:
                        linhas.append(f'     🔀 Frag.: {f.get("descricao","")}')
                if delims:
                    for d in delims[:2]:
                        linhas.append(f'     🟡 Delim.: {d.get("descricao","")}')
            else:
                linhas.append('     ✅ Nenhum homóglifo/fragmentação/delimitador detectado')

    # Erros
    if risco.get('erros'):
        linhas.append(f'\n▶ ERROS')
        for erro in risco['erros']:
            linhas.append(f'  ❌ {erro}')

    # Fluxo recomendado
    linhas.append(f'\n▶ FLUXO RECOMENDADO')
    nivel = risco.get('nivel_consolidado', 'CLEAN')
    if nivel == 'CRÍTICO':
        linhas.append('  Fluxo: BLOQUEAR → Revisão humana obrigatória')
        linhas.append('  Base legal: Res. CNJ 615/2025, arts. 2º, XI + 19, §3º')
        linhas.append('            + Manifestação CNIAJ 1/2026 (Tese 3)')
    elif nivel == 'ALTO':
        linhas.append('  Fluxo: BLOQUEAR → Revisão humana obrigatória')
    elif nivel == 'MÉDIO':
        linhas.append('  Fluxo: PROCESSAR → com tag de confiança reduzida + auditoria')
    elif nivel == 'BAIXO':
        linhas.append('  Fluxo: PROCESSAR → com registro em log')
    else:
        linhas.append('  Fluxo: PROCESSAR → normalmente')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Ferramenta: 46-scanner-pi-pipeline.py')
    linhas.append(f'Scanners: unicode, metadados, adversarial, forense, ocg_offpage, s4_homoglifos')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 5. MAIN
# ═══════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='Scanner PI Pipeline — Orquestrador completo de detecção\n'
                    'de prompt injection em documentos jurídicos.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o arquivo (PDF ou TXT)')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')
    parser.add_argument(
        '--quick', '-q',
        action='store_true',
        help='Modo rápido: pula análise forense (apenas PI)',
    )
    parser.add_argument(
        '--forensic-only', '-f',
        action='store_true',
        help='Apenas análise forense de IA (pula scanners PI)',
    )
    parser.add_argument(
        '--scanners',
        nargs='+',
        choices=['unicode', 'metadados', 'adversarial', 'forense', 'ocg_offpage', 's4_homoglifos'],
        help='Executar apenas scanners específicos',
    )

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
        sys.exit(1)

    # Determina quais scanners executar
    if args.forensic_only:
        scanners_ativos = {'forense': SCANNERS['forense']}
    elif args.scanners:
        scanners_ativos = {k: SCANNERS[k] for k in args.scanners}
    else:
        scanners_ativos = dict(SCANNERS)
        if args.quick:
            del scanners_ativos['forense']

    # Executa cada scanner
    resultados_scanners = {}
    executados = 0

    for nome, info in scanners_ativos.items():
        print(f'  → Executando: {info["descricao"]}...', file=sys.stderr)
        resultado = _executar_scanner(info['script'], args.documento)
        resultados_scanners[nome] = resultado
        executados += 1

    # Consolida risco
    risco = _consolidar_risco(resultados_scanners, scanners_ativos)

    # Monta resultado final
    resultado_final = {
        'documento': args.documento,
        'timestamp': datetime.now().isoformat(),
        'scanners_executados': executados,
        'modo': 'completo',
        'risco_consolidado': risco,
        'scanners': resultados_scanners,
    }

    if args.quick:
        resultado_final['modo'] = 'quick'
    elif args.forensic_only:
        resultado_final['modo'] = 'forensic_only'
    elif args.scanners:
        resultado_final['modo'] = f'custom: {", ".join(args.scanners)}'

    # Saída
    if args.json:
        saida = json.dumps(resultado_final, indent=2, ensure_ascii=False, default=str)
    else:
        saida = gerar_relatorio(resultado_final)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(saida)
        print(f'Relatório salvo em: {args.output}', file=sys.stderr)
    else:
        print(saida)

    # Exit code para automação
    nivel = risco.get('nivel_consolidado', 'CLEAN')
    if nivel == 'CRÍTICO':
        sys.exit(2)
    elif nivel == 'ALTO':
        sys.exit(2)
    elif nivel == 'MÉDIO':
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
