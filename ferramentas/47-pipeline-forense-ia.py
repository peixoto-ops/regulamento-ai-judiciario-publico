#!/usr/bin/env python3
"""
Módulo de ferramentas forenses para detecção de uso de IA em decisões judiciais.
Res. CNJ 615/2025 — uso prático por Luiz Peixoto (OAB/RJ 94.719)
"""

import re
import numpy as np
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ──────────────────────────────────────────────
# 1. ANÁLISE DE SIMILARIDADE TEXTUAL
# ──────────────────────────────────────────────

def analisar_similaridade(decisoes, limiar_suspeicao=0.85):
    """
    Analisa similaridade entre decisoes usando TF-IDF + cosine similarity.

    Args:
        decisoes: Lista de textos de decisoes
        limiar_suspeicao: Threshold para considerar alta similaridade (0-1)

    Returns:
        dict com matriz, pares suspeitos, similaridade media
    """
    if not decisoes or len(decisoes) < 2:
        return {"erro": "Pelo menos 2 decisoes sao necessarias"}

    vectorizer = TfidfVectorizer(
        max_df=0.85,
        min_df=2,
        ngram_range=(1, 3),
    )
    tfidf_matrix = vectorizer.fit_transform(decisoes)
    similarity_matrix = cosine_similarity(tfidf_matrix)

    pares_suspeitos = []
    n = len(decisoes)
    for i in range(n):
        for j in range(i + 1, n):
            sim = similarity_matrix[i][j]
            if sim > limiar_suspeicao:
                pares_suspeitos.append({
                    "par": (i, j),
                    "similaridade": round(float(sim), 4),
                })

    pares_suspeitos.sort(key=lambda x: x["similaridade"], reverse=True)
    triu = similarity_matrix[np.triu_indices(n, k=1)]

    return {
        "matriz": similarity_matrix.tolist(),
        "pares_suspeitos": pares_suspeitos,
        "similaridade_media": round(float(np.mean(triu)), 4),
        "coeficiente_variacao": round(
            float(np.std(triu) / (np.mean(triu) + 1e-10)), 4
        ),
        "n_pares_acima_limiar": len(pares_suspeitos),
    }


# ──────────────────────────────────────────────
# 2. CARACTERÍSTICAS TEXTUAIS
# ──────────────────────────────────────────────

CONECTIVOS_SUSPEITOS = [
    "destarte", "outrossim", "com efeito", "data venia",
    "nao obstante", "ante o exposto", "nesse sentido",
]

def extrair_caracteristicas(texto):
    """
    Extrai caracteristicas textuais de uma decisao judicial.
    """
    palavras = re.findall(r'\w+', texto.lower())
    frases = [
        s.strip() for s in texto.replace('\n', ' ').split('.')
        if len(s.strip()) > 5
    ]
    paragrafos = [
        p.strip() for p in texto.split('\n\n')
        if len(p.strip()) > 20
    ]

    freq_conectivos = sum(
        texto.lower().count(c) for c in CONECTIVOS_SUSPEITOS
    )

    juris_generica = sum([
        texto.lower().count('jurisprudencia pacifica'),
        texto.lower().count('entendimento consolidado'),
        texto.lower().count('sumula'),
        texto.lower().count('e pacifico'),
    ])

    tam_paragrafos = [len(p.split()) for p in paragrafos] if paragrafos else [1]
    cv_paragrafos = np.std(tam_paragrafos) / (np.mean(tam_paragrafos) + 1e-10)

    compr_frases = [len(f.split()) for f in frases] if frases else [1]

    return {
        "tamanho_total": len(palavras),
        "n_paragrafos": len(paragrafos),
        "n_frases": len(frases),
        "media_palavras_frase": round(float(np.mean(compr_frases)), 1),
        "std_palavras_frase": round(float(np.std(compr_frases)), 1),
        "cv_paragrafo": round(float(cv_paragrafos), 4),
        "freq_conectivos_suspeitos": freq_conectivos,
        "jurisprudencia_generica": juris_generica,
        "riqueza_lexical": round(len(set(palavras)) / (len(palavras) + 1e-10), 4),
        "uso_numeracao": bool(re.search(r'^\d+\.\s', texto, re.MULTILINE)),
    }


# ──────────────────────────────────────────────
# 3. BURSTINESS ANALYSIS
# ──────────────────────────────────────────────

def analisar_burstiness(texto):
    """
    Analisa burstiness lexical e de comprimento de frases.

    Textos humanos: maior burstiness (distribuicao irregular)
    Textos IA: baixa burstiness (distribuicao uniforme)
    """
    texto_limpo = re.sub(r'[^\w\s]', ' ', texto.lower())
    palavras = texto_limpo.split()
    total = len(palavras)
    if total == 0:
        return {"erro": "Texto vazio"}

    freq = Counter(palavras)
    raridades = [1.0 / (freq[p] / total) for p in palavras]
    burstiness_lex = np.std(raridades) / (np.mean(raridades) + 1e-10)

    frases = [
        s.strip() for s in texto.replace('\n', ' ').split('.')
        if len(s.strip()) > 5
    ]
    comprimentos = [len(f.split()) for f in frases]
    burstiness_fr = (
        np.std(comprimentos) / (np.mean(comprimentos) + 1e-10)
        if comprimentos else 0
    )

    return {
        "burstiness_lexical": round(float(burstiness_lex), 4),
        "burstiness_frases": round(float(burstiness_fr), 4),
        "media_comprimento_frases": round(float(np.mean(comprimentos)), 1),
        "std_comprimento_frases": round(float(np.std(comprimentos)), 1),
        "riqueza_lexical": round(len(set(palavras)) / total, 4),
        "n_palavras": total,
        "n_frases": len(frases),
    }


# ──────────────────────────────────────────────
# 4. CLASSIFICADOR BASEADO EM REGRAS
# ──────────────────────────────────────────────

def classificar_decisao(caracteristicas):
    """
    Classifica suspeita de uso de IA com base em regras heuristicas.
    Score de 0 (humano) a 10 (IA muito provavel).
    """
    score = 0
    evidencias = []

    if caracteristicas.get("cv_paragrafo", 1) < 0.4:
        score += 2
        evidencias.append("Paragrafos com tamanho muito uniforme (cv < 0.4)")

    if caracteristicas.get("freq_conectivos_suspeitos", 0) > 5:
        score += 2
        evidencias.append("Alta frequencia de conectivos formulaicos (>5)")

    if caracteristicas.get("jurisprudencia_generica", 0) > 3:
        score += 3
        evidencias.append("Mencoes genericas a jurisprudencia sem citacao")
    
    if caracteristicas.get("jurisprudencia_generica", 0) > 0:
        score += 1  # qualquer menção já é suspeita se isolada
    
    if caracteristicas.get("uso_numeracao", False):
        score += 1
        evidencias.append("Numeracao artificial de secoes")

    if caracteristicas.get("riqueza_lexical", 1) < 0.25:
        score += 1
        evidencias.append("Baixa riqueza lexical (< 0.25)")

    if caracteristicas.get("riqueza_lexical", 0) > 0.45:
        score -= 1  # alta riqueza lexical é sinal humano

    if caracteristicas.get("tamanho_total", 0) < 50:
        score = 0
        evidencias = ["Texto muito curto para analise confiavel"]

    if score < 0:
        score = 0

    score = min(score, 10)

    if score >= 7:
        nivel = "ALTO"
        interpretacao = "Suspeita forte de uso de IA. Considere impugnacao."
    elif score >= 4:
        nivel = "MODERADO"
        interpretacao = "Suspeita moderada. Recomenda-se analise mais aprofundada."
    else:
        nivel = "BAIXO"
        interpretacao = "Baixa suspeita de IA. Pode ser redacao humana."

    return {
        "score_ia": score,
        "max_score": 10,
        "nivel_suspeicao": nivel,
        "evidencias": evidencias,
        "interpretacao": interpretacao,
    }


# ──────────────────────────────────────────────
# 5. LISTA DE VERIFICACAO (CHECKLIST)
# ──────────────────────────────────────────────

CHECKLIST = {
    "Passo 1 — Analise Preliminar (5 min)": [
        "A decisao menciona uso de IA? (Se sim, qual sistema? Versao? Sinapses?)",
        "A decisao tem numeracao artificial de paragrafos?",
        "Ha conectivos formulaicos em excesso? (destarte, outrossim, com efeito)",
    ],
    "Passo 2 — Analise Detalhada (15 min)": [
        "A decisao enfrenta argumentos especificos das partes? (art. 489, 1o, CPC)",
        "Cita precedentes com numero do processo e relator?",
        "Usa expressoes como 'jurisprudencia pacifica' sem identificacao?",
        "Paragrafos com comprimento artificialmente uniforme?",
        "Ha mencao a 'toda a producao da IA foi conferida por acao humana'?",
    ],
    "Passo 3 — Analise Comparativa (30 min)": [
        "Coletar 3-5 outras decisoes do mesmo juiz na mesma data (DJE)",
        "Comparar estrutura textual entre elas",
        "Comparar linguagem, conectivos, padroes de paragrafo",
        "Verificar se ha repeticoes de templates",
    ],
    "Passo 4 — Analise Computacional (opcional)": [
        "Executar pipeline de extracao de caracteristicas",
        "Calcular similaridade entre decisoes do corpus",
        "Verificar perplexidade e burstiness",
        "Aplicar detectores online (GPTZero, IsGen, ZeroGPT)",
    ],
}


def checklist_interativo():
    """
    Exibe checklist interativo no terminal.
    """
    print("=" * 70)
    print("CHECKLIST FORENSE — DETECCAO DE USO DE IA EM DECISOES JUDICIAIS")
    print("=" * 70)
    print()

    total = 0
    marcados = 0

    for secao, itens in CHECKLIST.items():
        print(f"\n  {secao}")
        print("  " + "-" * len(secao))
        for i, item in enumerate(itens, 1):
            total += 1
            print(f"    [{i}] {item}")

    print()
    print(f"\n  Total de itens: {total}")
    print("  Quanto mais itens marcados, maior a suspeita.")
    print()


# ──────────────────────────────────────────────
# 6. PIPELINE COMPLETO
# ──────────────────────────────────────────────

def pipeline_completo(decisao_texto):
    """
    Pipeline completo de analise forense de uma decisao judicial.
    """
    caracteristicas = extrair_caracteristicas(decisao_texto)
    classificacao = classificar_decisao(caracteristicas)
    burstiness = analisar_burstiness(decisao_texto)

    return {
        "classificacao": classificacao,
        "caracteristicas": caracteristicas,
        "burstiness": burstiness,
    }


def relatorio_forense(decisao_texto):
    """
    Gera relatorio textual completo para uso em peticao.
    """
    resultado = pipeline_completo(decisao_texto)
    c = resultado["classificacao"]
    b = resultado["burstiness"]
    car = resultado["caracteristicas"]

    linhas = [
        "=" * 60,
        "RELATORIO FORENSE — DETECCAO DE IA EM DECISAO JUDICIAL",
        "=" * 60,
        "",
        f"Score de suspeicao: {c['score_ia']}/{c['max_score']}",
        f"Nivel: {c['nivel_suspeicao']}",
        f"Interpretacao: {c['interpretacao']}",
        "",
        "--- Evidencias Encontradas ---",
    ]
    for e in c["evidencias"]:
        linhas.append(f"  * {e}")
    if not c["evidencias"]:
        linhas.append("  (nenhuma evidencia significativa)")

    linhas += [
        "",
        "--- Metricas de Burstiness ---",
        f"  Burstiness lexical: {b.get('burstiness_lexical', 'N/A')}",
        f"  Burstiness frasal:  {b.get('burstiness_frases', 'N/A')}",
        f"  Riqueza lexical:    {b.get('riqueza_lexical', 'N/A')}",
        f"  N palavras:         {b.get('n_palavras', 'N/A')}",
        "",
        "--- Caracteristicas Textuais ---",
        f"  CV paragrafo:            {car.get('cv_paragrafo', 'N/A')}",
        f"  Conectivos suspeitos:    {car.get('freq_conectivos_suspeitos', 'N/A')}",
        f"  Jurisprudencia generica: {car.get('jurisprudencia_generica', 'N/A')}",
        f"  Numeracao:               {car.get('uso_numeracao', 'N/A')}",
        "",
        f"Data: {__import__('datetime').datetime.now().strftime('%d/%m/%Y %H:%M')}",
        "=" * 60,
    ]
    return "\n".join(linhas)


# ──────────────────────────────────────────────
# 7. TESTE / DEMONSTRACAO
# ──────────────────────────────────────────────

def exemplo_uso():
    """
    Demonstra o uso do pipeline com textos de exemplo.
    """
    decisao_suspeita = """
Vistos etc.

1. RELATORIO

O autor ajuizou a presente acao em face do reu, alegando que sofreu danos.
Destarte, requer a condenacao do reu ao pagamento de indenizacao.

2. FUNDAMENTACAO

2.1. Da preliminar

Com efeito, a preliminar de ilegitimidade passiva deve ser rejeitada.
A jurisprudencia pacifica do STJ e no sentido da legitimidade.

2.2. Do merito

Nesse sentido, a responsabilidade civil do fornecedor e objetiva.
Ante o exposto, resta configurado o dano moral in re ipsa.
Outrossim, os juros de mora incidem desde a citacao.

3. DISPOSITIVO

Ante o exposto, JULGO PROCEDENTE o pedido para condenar o reu ao pagamento
de indenizacao por danos morais no valor de R$ 5.000,00.
    """.strip()

    print(relatorio_forense(decisao_suspeita))

    # Comparar similaridade entre versoes
    decisao2 = decisao_suspeita.replace("R$ 5.000,00", "R$ 10.000,00")
    decisao3 = decisao_suspeita.replace("autor", "requerente").replace("reu", "requerido")

    simil = analisar_similaridade([decisao_suspeita, decisao2, decisao3])
    print(f"\nSimilaridade entre decisoes: {simil.get('similaridade_media', 'N/A')}")
    print(f"Pares acima do limiar: {simil.get('n_pares_acima_limiar', 'N/A')}")
    for p in simil.get("pares_suspeitos", []):
        print(f"  Par {p['par']}: {p['similaridade']}")


if __name__ == "__main__":
    exemplo_uso()
