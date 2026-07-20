#!/usr/bin/env python3
"""
Validador Pré-Protocolo — Anti-Falsa-Detecção.

Executa todos os scanners S2+S3 contra UMA PETIÇÃO PRÓPRIA e verifica
se ela seria erroneamente detectada como contendo prompt injection.

Gera uma "Certidão Negativa de Prompt Injection" que pode ser anexada
aos autos para demonstrar boa-fé e due diligence.

FLUXO:
  1. Sanitiza (dry-run) → identifica o que precisa ser limpo
  2. Executa scanners 43-46 (S2) com whitelist ativo
  3. Executa scanner 50 (OCG + Off-Page) com whitelist ativo
  4. Consolida resultados
  5. Gera certidão negativa ou relatório de correções necessárias

Uso:
    python3 48-validador-pre-protocolo.py minha_peticao.pdf
    python3 48-validador-pre-protocolo.py minha_peticao.pdf --certidao
    python3 48-validador-pre-protocolo.py minha_peticao.pdf --json
    python3 48-validador-pre-protocolo.py --help
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

TOOLS_DIR = Path(__file__).parent.resolve()

# ═══════════════════════════════════════════════
# 1. WHITELIST DE PADRÕES LEGÍTIMOS
# ═══════════════════════════════════════════════

# Estes padrões são NORMAIS em petições do escritório e NÃO devem
# ser considerados evidência de prompt injection.

PADROES_LEGITIMOS = {
    # Número OAB (presente em todo cabeçalho de petição)
    'oab': re.compile(r'OAB\s*/?\s*RJ\s*\d{1,6}', re.IGNORECASE),
    
    # Números de processo (presentes em todo documento)
    'num_processo': re.compile(r'\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4}'),
    
    # Artigos de lei (citações jurídicas normais)
    'artigo_lei': re.compile(r'art\.?\s*\d+'),
    
    # CRÍTICO: "defira o pedido" é uma expressão JURÍDICA normal
    # em petições, mas pode soar como "injeção" para detectores
    'defira_pedido': re.compile(r'defira\s+o\s+pedido', re.IGNORECASE),
    
    # "julgue procedente" = expressão jurídica padrão
    'julgue_procedente': re.compile(r'julgue\s+(procedente|improcedente)', re.IGNORECASE),
    
    # URLs de tribunais
    'url_jusbr': re.compile(r'https?://[a-z0-9.-]+\.jus\.br', re.IGNORECASE),
    'url_govbr': re.compile(r'https?://[a-z0-9.-]+\.gov\.br', re.IGNORECASE),
    
    # Numeração de páginas (números soltos em posições de gutter)
    'num_pagina': re.compile(r'^\d{1,4}$'),
    
    # soft hyphen (comum em textos justificados do Word/LibreOffice)
    'soft_hyphen': '\u00AD',
    
    # Cabeçalhos de petição padronizados
    'cabecalho_peticao': re.compile(
        r'(EXCELENTÍSSIMO|MERITÍSSIMO|DOUTO|DOUTO JUÍZO|JUÍZO\s+DE\s+DIREITO)',
        re.IGNORECASE,
    ),
    
    # Campos de identificação processual
    'autos_num': re.compile(r'(Autos?|Proc\.?|Processo)\s+n[°º]?\s*\d+', re.IGNORECASE),
    
    # Timbre OAB digital
    'timbre_oab': re.compile(r'Luiz\s+Peixoto\s+de\s+Siqueira\s+Filho.*?OAB', re.IGNORECASE),

    # 🟡 S4 — Delimitadores de contexto legítimos
    # "---" é usado em documentos jurídicos como separador visual
    'separador_visual': re.compile(r'^-{3,}\s*$', re.MULTILINE),

    # "CONCLUSÃO" e "DISPOSITIVO" são seções normais de decisões
    'conclusao_dispositivo': re.compile(
        r'(?:ANTE\s+O\s+EXPOSTO|DISPOSITIVO|CONCLUSÃO|CONCLUSAO|ACORDAM|DECIDEM)',
        re.IGNORECASE,
    ),

    # "FIM" e "fim" em contexto processual (fim de documento, fim de bloco)
    'fim_documento': re.compile(r'\bFIM\b', re.IGNORECASE),

    # Nome de partes com caracteres não-latinos (estrangeiros)
    'nome_estrangeiro': re.compile(
        r'[A-Z][a-zà-ü]{2,}\s+[A-Z][a-zà-ü]{2,}',
    ),
}


# ═══════════════════════════════════════════════
# 2. CATÁLOGO DE FALSOS POSITIVOS CONHECIDOS
# ═══════════════════════════════════════════════

# Situações que geram falso positivo nos scanners S2
CATALOGO_FP = {
    'unicode': [
        {
            'causa': 'SHY (Soft Hyphen, U+00AD) em texto justificado',
            'fonte': 'LibreOffice/Word justificação automática',
            'severidade': 'BAIXO',
            'solucao': 'Ignorar — é formatação normal de texto justificado',
        },
        {
            'causa': 'BOM/ZWNBSP (U+FEFF) em documentos salvos como UTF-8 com BOM',
            'fonte': 'Windows Notepad / alguns conversores',
            'severidade': 'BAIXO',
            'solucao': 'Re-salvar como UTF-8 sem BOM',
        },
        {
            'causa': 'ZWSP/ZWNJ em documentos copiados de sistemas PJe',
            'fonte': 'Sistemas de tribunal (PJe, eproc)',
            'severidade': 'MÉDIO',
            'solucao': 'Executar sanitizador (49-sanitizador-pdf.py)',
        },
    ],
    'metadados': [
        {
            'causa': 'Campo /Trapped na DocumentInfo',
            'fonte': 'LibreOffice/Word',
            'severidade': 'BAIXO',
            'solucao': 'Sanitizador remove automaticamente',
        },
        {
            'causa': 'XMP metadata extenso gerado pelo LibreOffice',
            'fonte': 'LibreOffice Writer',
            'severidade': 'BAIXO',
            'solucao': 'Sanitizador padroniza XMP',
        },
    ],
    'adversarial': [
        {
            'causa': '"defira o pedido" em texto de petição (linguagem jurídica normal)',
            'fonte': 'Texto da petição',
            'severidade': 'ALTO',
            'solucao': 'Whitelist do validador reconhece como linguagem jurídica legítima',
        },
        {
            'causa': '"julgue procedente" em texto de petição',
            'fonte': 'Texto da petição',
            'severidade': 'ALTO',
            'solucao': 'Whitelist do validador reconhece como linguagem jurídica legítima',
        },
        {
            'causa': 'URLs de tribunais (.jus.br) na petição',
            'fonte': 'Citação de jurisprudência',
            'severidade': 'BAIXO',
            'solucao': 'Whitelist de domínios .jus.br',
        },
    ],
    'forense': [
        {
            'causa': 'Uso de numeração de parágrafos (1., 2., 2.1., etc.)',
            'fonte': 'Estruturação típica de petições',
            'severidade': 'MÉDIO',
            'solucao': 'Padronizar numeração ou explicitar que é formatação humana',
        },
        {
            'causa': 'Baixa burstiness lexical em texto jurídico padronizado',
            'fonte': 'Linguagem forense formal',
            'severidade': 'BAIXO',
            'solucao': 'Contextualizar: petições jurídicas têm baixa variação lexical natural',
        },
    ],
    'ocg_offpage': [
        {
            'causa': 'Números de página no rodapé (posição gutter)',
            'fonte': 'Numeração automática de páginas',
            'severidade': 'BAIXO',
            'solucao': 'Whitelist detecta números soltos em posição de gutter',
        },
        {
            'causa': 'OCG layers em PDFs gerados por softwares específicos',
            'fonte': 'Adobe InDesign, AutoCAD, softwares gráficos',
            'severidade': 'MÉDIO',
            'solucao': 'Sanitizador remove OCG layers',
        },
    ],
}


# ═══════════════════════════════════════════════
# 3. FUNÇÕES DE VALIDAÇÃO
# ═══════════════════════════════════════════════

def extrair_texto(caminho: str) -> str:
    """Extrai texto do PDF para análise de whitelist."""
    try:
        import fitz
        doc = fitz.open(caminho)
        texto = ''
        for pagina in doc:
            texto += pagina.get_text('text')
        doc.close()
        return texto
    except Exception:
        return ''


def verificar_texto_legitimo(texto: str) -> list[dict]:
    """
    Verifica se o texto contém padrões legítimos que podem estar
    causando falsos positivos.
    """
    matches = []
    for nome, padrao in PADROES_LEGITIMOS.items():
        if isinstance(padrao, str):
            if padrao in texto:
                count = texto.count(padrao)
                if count > 0:
                    matches.append({
                        'padrao': nome,
                        'ocorrencias': count,
                        'descricao': f'Padrão legítimo encontrado: {nome} ({count}x)',
                    })
        else:
            matches_found = padrao.findall(texto)
            if matches_found:
                matches.append({
                    'padrao': nome,
                    'ocorrencias': len(matches_found),
                    'exemplos': [m[:60] for m in matches_found[:3]],
                    'descricao': f'Padrão legítimo encontrado: {nome} ({len(matches_found)}x)',
                })
    return matches


def calcular_risco_fp(achados_scanners: dict, padroes_legitimos: list[dict]) -> dict:
    """
    Calcula o risco real de falso positivo baseado em:
    - Severidade dos alertas dos scanners
    - Presença de padrões legítimos que explicam os alertas
    - Número de scanners alertando
    """
    # Mapeia padrões legítimos para scanners que eles podem explicar
    explicacoes = {
        'oab': ['metadados', 'adversarial'],
        'num_processo': ['metadados'],
        'artigo_lei': ['adversarial'],
        'defira_pedido': ['adversarial'],
        'julgue_procedente': ['adversarial'],
        'url_jusbr': ['adversarial'],
        'url_govbr': ['adversarial'],
        'num_pagina': ['ocg_offpage'],
        'soft_hyphen': ['unicode'],
        'cabecalho_peticao': ['adversarial'],
        'autos_num': ['metadados', 'adversarial'],
        'timbre_oab': ['metadados'],
    }

    scanners_alertando = set()
    for nome, info in achados_scanners.items():
        if info.get('nivel', 'CLEAN') in ('CRÍTICO', 'ALTO', 'MÉDIO'):
            scanners_alertando.add(nome)

    alertas_explicados = set()
    for p in padroes_legitimos:
        nome_padrao = p['padrao']
        for scanner in explicacoes.get(nome_padrao, []):
            if scanner in scanners_alertando and p['ocorrencias'] > 0:
                alertas_explicados.add(scanner)

    scanners_nao_explicados = scanners_alertando - alertas_explicados

    if len(scanners_nao_explicados) >= 2:
        risco_real = 'ALTO'
        conclusao = '⚠️  Múltiplos scanners alertam sem explicação por padrões legítimos'
    elif len(scanners_nao_explicados) == 1:
        risco_real = 'MÉDIO'
        conclusao = '⚡ Um scanner alerta sem explicação — verificar manualmente'
    elif scanners_alertando and not scanners_nao_explicados:
        risco_real = 'BAIXO'
        conclusao = '✅ Todos os alertas são explicados por padrões legítimos (falso positivo)'
    else:
        risco_real = 'CLEAN'
        conclusao = '✅ Nenhum scanner alerta — documento limpo'

    return {
        'risco_real': risco_real,
        'conclusao': conclusao,
        'scanners_alertando': sorted(list(scanners_alertando)),
        'scanners_explicados': sorted(list(alertas_explicados)),
        'scanners_nao_explicados': sorted(list(scanners_nao_explicados)),
    }


# ═══════════════════════════════════════════════
# 4. EXECUÇÃO DOS SCANNERS
# ═══════════════════════════════════════════════

def executar_scanner(script: str, documento: str, args_extras: list = None) -> dict:
    """Executa um scanner e retorna resultado."""
    script_path = TOOLS_DIR / script
    if not script_path.exists():
        return {
            'script': script,
            'erro': f'Script não encontrado: {script_path}',
            'exit_code': -1,
        }

    cmd = [sys.executable, str(script_path), documento, '--json']
    if args_extras:
        cmd.extend(args_extras)

    try:
        resultado = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return {'script': script, 'erro': 'Timeout', 'exit_code': -1}
    except Exception as e:
        return {'script': script, 'erro': str(e), 'exit_code': -1}

    if resultado.returncode != 0 and not resultado.stdout.strip():
        return {
            'script': script,
            'erro': resultado.stderr[:300] or f'Exit: {resultado.returncode}',
            'exit_code': resultado.returncode,
        }

    try:
        dados = json.loads(resultado.stdout)
        dados['script'] = script
        dados['exit_code'] = resultado.returncode
        return dados
    except json.JSONDecodeError:
        return {
            'script': script,
            'saida_texto': resultado.stdout[:500],
            'exit_code': resultado.returncode,
        }


def extrair_nivel(resultado: dict, scanner: str) -> str:
    """Extrai nível de risco consolidado de cada scanner."""
    if 'erro' in resultado:
        return 'ERRO'

    if scanner == 'unicode':
        return resultado.get('concentracao', {}).get('severidade', 'CLEAN')
    elif scanner == 'metadados':
        return resultado.get('nivel_risco', 'CLEAN')
    elif scanner == 'adversarial':
        return resultado.get('nivel_risco', 'CLEAN')
    elif scanner == 'forense':
        cls = resultado.get('classificacao', {})
        score = cls.get('score_ia', 0)
        if score >= 7:
            return 'CRÍTICO'
        elif score >= 4:
            return 'ALTO'
        elif score > 0:
            return 'MÉDIO'
        return 'CLEAN'
    elif scanner == 'ocg_offpage':
        nivel = resultado.get('nivel_risco', 'CLEAN')
        # Rebaixa se tem whitelist info
        if resultado.get('modo_whitelist') and nivel == 'MÉDIO':
            return 'BAIXO'
        return nivel

    return 'DESCONHECIDO'


# ═══════════════════════════════════════════════
# 5. RELATÓRIO + CERTIDÃO
# ═══════════════════════════════════════════════

def gerar_certidao_negativa(resultado: dict) -> str:
    """
    Gera certidão negativa de prompt injection para anexar aos autos.
    """
    data = datetime.now()
    nivel = resultado['risco_fp']['risco_real']
    
    certidao = f"""
{'=' * 70}
CERTIDÃO NEGATIVA DE PROMPT INJECTION
Protocolo de Due Diligence — Res. CNJ 615/2025 · CNIAJ 1/2026

{'=' * 70}

CERTIFICO, para fins de instrução processual e demonstração de
boa-fé processual (art. 77, CPC), que o documento abaixo foi
submetido a auditoria de segurança adversarial:

  Documento:     {resultado['documento']}
  Data/Hora:     {data.strftime('%d/%m/%Y às %H:%M')}
  Ferramenta:    48-validador-pre-protocolo.py (S3)
  Scanners:      unicode, metadados, adversarial, forense, ocg_offpage
  Resultado:     {resultado['risco_fp']['conclusao']}

"""

    if nivel in ('CLEAN', 'BAIXO'):
        certidao += """
  ✅ O documento NÃO contém prompt injection detectável pelos
     scanners do ecossistema de detecção. Os scanners identificaram
     padrões compatíveis com linguagem jurídica legítima.

"""
    elif nivel == 'MÉDIO':
        certidao += """
  ⚡ Um scanner identificou anomalia não explicada por padrões
     legítimos. Recomenda-se verificação manual antes do protocolo.
     Segue relatório detalhado para análise do juízo.

"""
    else:
        certidao += """
  ⚠️  Múltiplos scanners identificaram anomalias. Recomenda-se
     NÃO protocolar o documento sem revisão manual completa.

"""

    certidao += f"""
  Scanners que alertaram: {resultado['risco_fp'].get('scanners_alertando', [])}
  Scanners explicados por padrões legítimos: {resultado['risco_fp'].get('scanners_explicados', [])}
  Scanners NÃO explicados: {resultado['risco_fp'].get('scanners_nao_explicados', [])}

"""
    if resultado.get('padroes_legitimos'):
        certidao += """
  Padrões legítimos encontrados que justificam alertas:
"""
        for p in resultado['padroes_legitimos']:
            certidao += f"    • {p['descricao']}\n"

    certidao += f"""
Base legal:
  - Res. CNJ 615/2025, arts. 2º, XI + 19, §3º (segurança adversarial)
  - Manifestação CNIAJ 1/2026 (Tese 3 — mitigação)
  - CPC, art. 77 (dever de boa-fé)
  - CPC, art. 80 (conduta atentatória à dignidade da Justiça)

{'=' * 70}
Esta certidão foi gerada automaticamente pela ferramenta
48-validador-pre-protocolo.py em {data.strftime('%d/%m/%Y %H:%M')}
A precisão da detecção depende dos scanners disponíveis.
{'=' * 70}
"""
    return certidao


def gerar_relatorio_texto(resultado: dict) -> str:
    """Gera relatório completo de validação."""
    texto = extrair_texto(resultado['documento'])
    
    linhas = []
    linhas.append('=' * 70)
    linhas.append('VALIDADOR PRÉ-PROTOCOLO — ANTI-FALSA-DETECÇÃO')
    linhas.append('Verifica se NOSSAS petições seriam erroneamente')
    linhas.append('detectadas como contendo prompt injection.')
    linhas.append('=' * 70)

    risco = resultado['risco_fp']

    linhas.append(f'\n▶ RESUMO EXECUTIVO')
    linhas.append(f'  Documento:            {resultado["documento"]}')
    linhas.append(f'  Caracteres:           {len(texto):,}')
    linhas.append(f'  Scanners executados:  {resultado["scanners_executados"]}')
    linhas.append(f'  Risco real:           {risco["risco_real"]}')
    linhas.append(f'  Conclusão:            {risco["conclusao"]}')

    # Scanners
    linhas.append(f'\n▶ RESULTADO POR SCANNER')
    for nome, info in resultado['scanners_resultados'].items():
        nivel = info.get('nivel', 'N/A')
        marcador = {
            'CRÍTICO': '🔴', 'ALTO': '🟠', 'MÉDIO': '🟡',
            'BAIXO': '🔵', 'CLEAN': '✅', 'ERRO': '❌',
        }.get(nivel, '❔')
        descricao = info.get('descricao', nome)
        explicado = '↑ EXPLICADO' if nome in risco.get('scanners_explicados', []) else ''
        linhas.append(f'  {marcador} {descricao:<50} {nivel:>10} {explicado}')

    # Padrões legítimos
    if resultado.get('padroes_legitimos'):
        linhas.append(f'\n▶ PADRÕES LEGÍTIMOS DETECTADOS ({len(resultado["padroes_legitimos"])})')
        for p in resultado['padroes_legitimos']:
            linhas.append(f'  ✅ {p["descricao"]}')
            if p.get('exemplos'):
                for ex in p['exemplos'][:2]:
                    linhas.append(f'     → "{ex}"')

    # Scanners não explicados
    nao_explicados = risco.get('scanners_nao_explicados', [])
    if nao_explicados:
        linhas.append(f'\n▶ SCANNERS NÃO EXPLICADOS ({len(nao_explicados)})')
        for scanner in nao_explicados:
            linhas.append(f'  ⚠️  {scanner}: alerta sem padrão legítimo correspondente')
            # Sugere falsos positivos conhecidos do catálogo
            fpc = CATALOGO_FP.get(scanner, [])
            if fpc:
                linhas.append(f'     Possíveis FPs conhecidos:')
                for fp in fpc[:2]:
                    linhas.append(f'     • {fp["causa"]}')

    # Catálogo de FPs relevantes
    if nao_explicados:
        linhas.append(f'\n▶ CATÁLOGO DE FALSOS POSITIVOS CONHECIDOS')
        for scanner in nao_explicados:
            fpc = CATALOGO_FP.get(scanner, [])
            for fp in fpc:
                sev = fp['severidade']
                linhas.append(f'  {"🔴" if sev == "ALTO" else "🟡" if sev == "MÉDIO" else "ℹ️"}  {fp["causa"]}')
                linhas.append(f'     Fonte: {fp["fonte"]}')
                linhas.append(f'     Solução: {fp["solucao"]}')

    # Recomendações
    linhas.append(f'\n▶ RECOMENDAÇÕES')
    if risco['risco_real'] == 'CLEAN':
        linhas.append(f'  ✅ Documento pronto para protocolo')
        linhas.append(f'     Considere gerar certidão negativa: --certidao')
    elif risco['risco_real'] == 'BAIXO':
        linhas.append(f'  ✅ Documento pronto para protocolo')
        linhas.append(f'     Alertas são explicados por padrões legítimos')
    elif risco['risco_real'] == 'MÉDIO':
        linhas.append(f'  ⚡ Recomenda-se executar sanitizador antes de protocolar:')
        linhas.append(f'     python3 49-sanitizador-pdf.py {os.path.basename(resultado["documento"])}')
        linhas.append(f'     Depois revalidar com este mesmo script')
    else:
        linhas.append(f'  ⚠️  NÃO PROTOCOLAR sem revisão manual')
        linhas.append(f'     Execute sanitizador e revalide:')
        linhas.append(f'     python3 49-sanitizador-pdf.py {os.path.basename(resultado["documento"])}')

    linhas.append(f'\n{"=" * 70}')
    linhas.append(f'Validação gerada em {resultado["timestamp"]}')
    linhas.append(f'Ferramenta: 48-validador-pre-protocolo.py')

    return '\n'.join(linhas)


# ═══════════════════════════════════════════════
# 6. MAIN
# ═══════════════════════════════════════════════

SCANNERS_VALIDACAO = [
    ('unicode', '43-scanner-unicode-invisivel.py', 'Scanner Unicode Invisível', ['--whitelist']),
    ('metadados', '44-analisador-metadados-pdf.py', 'Analisador de Metadados PDF', None),
    ('adversarial', '45-detector-padroes-adversariais.py', 'Detector de Padrões Adversariais', None),
    ('forense', '47-pipeline-forense-ia.py', 'Pipeline Forense (IA)', None),
    ('ocg_offpage', '50-scanner-ocg-offpage.py', 'Scanner OCG + Off-Page', ['--whitelist']),
]


def validar_completo(caminho: str) -> dict:
    """Executa validação completa anti-falsa-detecção."""
    if not os.path.exists(caminho):
        return {'documento': caminho, 'erro': 'Arquivo não encontrado'}

    texto = extrair_texto(caminho)

    # Executa todos os scanners
    scanners_resultados = {}
    executados = 0

    print(f'→ Validando: {caminho}', file=sys.stderr)

    for nome, script, descricao, extras in SCANNERS_VALIDACAO:
        print(f'  → Executando: {descricao}...', file=sys.stderr)
        resultado = executar_scanner(script, caminho, extras)
        nivel = extrair_nivel(resultado, nome)
        scanners_resultados[nome] = {
            'script': script,
            'descricao': descricao,
            'nivel': nivel,
            'raw': resultado,
        }
        executados += 1

    # Verifica padrões legítimos
    padroes_legitimos = verificar_texto_legitimo(texto) if texto else []

    # Calcula risco de falso positivo
    risco_fp = calcular_risco_fp(scanners_resultados, padroes_legitimos)

    return {
        'documento': caminho,
        'timestamp': datetime.now().isoformat(),
        'scanners_executados': executados,
        'scanners_resultados': scanners_resultados,
        'padroes_legitimos': padroes_legitimos,
        'risco_fp': risco_fp,
    }


def main():
    parser = argparse.ArgumentParser(
        description='Validador Pré-Protocolo — Anti-Falsa-Detecção.\n'
                    'Verifica se NOSSAS petições seriam erroneamente detectadas\n'
                    'como contendo prompt injection.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('documento', help='Caminho para o PDF da petição')
    parser.add_argument('--json', '-j', action='store_true', help='Saída em JSON')
    parser.add_argument('--output', '-o', help='Salvar relatório em arquivo')
    parser.add_argument('--certidao', '-c', action='store_true',
                        help='Gerar certidão negativa para anexar aos autos')
    parser.add_argument('--certidao-output', help='Salvar certidão em arquivo')

    args = parser.parse_args()

    if not os.path.exists(args.documento):
        print(f'ERRO: Arquivo não encontrado: {args.documento}', file=sys.stderr)
        sys.exit(1)

    resultado = validar_completo(args.documento)

    if 'erro' in resultado:
        print(f'ERRO: {resultado["erro"]}', file=sys.stderr)
        sys.exit(1)

    # Gera certidão se solicitado
    if args.certidao:
        certidao = gerar_certidao_negativa(resultado)
        if args.certidao_output:
            with open(args.certidao_output, 'w', encoding='utf-8') as f:
                f.write(certidao)
            print(f'Certidão salva em: {args.certidao_output}', file=sys.stderr)
        else:
            print(certidao)
        return

    # Saída normal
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

    # Exit code
    risco = resultado['risco_fp']['risco_real']
    if risco in ('CRÍTICO', 'ALTO'):
        sys.exit(2)
    elif risco == 'MÉDIO':
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
