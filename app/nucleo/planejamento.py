"""Planejamento guiado: perguntas simples -> matriz de planejamento estratégico.

Atende ao item 1 do Desafio 01: "guiar o gestor com perguntas simples para gerar a matriz
de planejamento estratégico: missão, visão, objetivos e metas".

No protótipo, a "IA" que transforma as respostas na matriz é SIMULADA por regras
(limpeza de linguagem falada + detecção de temas). Na versão real, um LLM redigiria
a matriz em JSON validado, e a ONG revisaria e aprovaria do mesmo jeito.
"""
import re

from . import indicadores

PERGUNTAS = [
    ("proposito", "1 de 5 · Por que a Juntas existe? Conte do seu jeito, pode ser bem simples."),
    ("futuro", "2 de 5 · Onde vocês querem estar daqui a 3 anos?"),
    ("prioridades", "3 de 5 · O que é mais importante fazer em 2027? Pode citar várias coisas."),
    ("resultado", "4 de 5 · Como vocês vão saber que deu certo?"),
    ("horas", "5 de 5 · Quantas horas por semana a equipe toda consegue dedicar, mais ou menos?"),
]

# Respostas da entrevista sintética (entrevista_gestora_transcricao.csv) usadas como sugestão na demo
ID_ENTREVISTA = {"proposito": "1", "futuro": "2", "prioridades": "3", "resultado": "8", "horas": "6"}

# tema -> (palavras, objetivo estratégico, meta SMART relacionada)
TEMAS = [
    (("oficina", "costura", "capacita"), "Fortalecer as oficinas de geração de renda", "S2"),
    (("feira",), "Fazer a feira crescer como fonte de renda", "S4"),
    (("dinheiro", "doaç", "doac", "recurso", "captar", "apoiador"), "Garantir recursos e transparência para quem doa", "S5"),
    (("voluntári", "voluntari", "equipe"), "Organizar e ampliar a equipe de voluntárias", "S3"),
    (("dobro", "atender", "mais mulheres", "mães", "maes"), "Atender mais mães, com qualidade", "S1"),
    (("palestra", "inclus", "neurodiverg", "espectro"), "Levar informação e inclusão às famílias", "S6"),
    (("sede", "espaço nosso", "espaco nosso", "espaço próprio"), "Conquistar a sede própria", "S7"),
]

FALADO = [
    (r"\ba gente existe pra\b", "Existimos para"), (r"\ba gente\b", "nós"), (r"\bpra\b", "para"),
    (r"\bdaqui\b", "da nossa comunidade"), (r",?\s*\bsabe\b\??", ""), (r"\bné\b[…,.]*", ""), (r"^\s*(ah|então|bom),?\s*", ""),
    (r"\bqueria\b", ""), (r"\s+,", ","), (r"\s{2,}", " "),
]


def _limpar(texto):
    t = texto.strip()
    for padrao, troca in FALADO:
        t = re.sub(padrao, troca, t, flags=re.IGNORECASE)
    return t.strip(" ,.")


def _primeira_frase(texto):
    return re.split(r"(?<=[.!?])\s+", texto.strip())[0]


def respostas_da_entrevista(entrevista):
    por_id = {l["id"]: l["resposta_transcrita"] for l in entrevista}
    return {chave: por_id.get(i, "") for chave, i in ID_ENTREVISTA.items()}


def detectar_objetivos(*textos, limite=4):
    """Temas na ordem em que aparecem; 'X primeiro' sobe para o topo."""
    texto = " ".join(textos).lower()
    achados = []
    for palavras, objetivo, meta in TEMAS:
        posicoes = [texto.find(p) for p in palavras if p in texto]
        if posicoes:
            achados.append((min(posicoes), objetivo, meta, palavras))
    achados.sort()
    primeiro = re.search(r"(\w+)\s+primeiro", texto)
    if primeiro:
        for i, (_, _, _, palavras) in enumerate(achados):
            if any(primeiro.group(1).startswith(p[:5]) for p in palavras):
                achados.insert(0, achados.pop(i))
                break
    return [{"objetivo": o, "meta": m} for _, o, m, _ in achados[:limite]]


def gerar_matriz(respostas, estado):
    """Gera a matriz: missão, visão, objetivos -> metas SMART -> 5W2H -> tarefas da semana."""
    missao = _limpar(_primeira_frase(respostas.get("proposito", "")))
    missao = missao[:1].upper() + missao[1:] + "." if missao else ""
    partes = []
    for parte in re.split(r"[.?!]\s*", respostas.get("futuro", "")):
        parte = re.sub(r"^\s*(ah,?\s*)?(e\s+)?", "", _limpar(parte), flags=re.IGNORECASE).strip(" ,")
        if parte:
            partes.append(parte[:1].lower() + parte[1:])
    futuro = (", ".join(partes[:-1]) + " e " + partes[-1]) if len(partes) > 1 else "".join(partes)
    visao = f"Até 2029: {futuro}." if futuro else ""
    metas = {m["id"]: m for m in estado.metas_smart}
    objetivos = []
    for o in detectar_objetivos(respostas.get("prioridades", ""), respostas.get("futuro", "")):
        meta = metas.get(o["meta"])
        origens = [x.strip() for x in meta["origem"].split(";")] if meta else []
        objetivos.append({
            "objetivo": o["objetivo"],
            "meta": meta,
            "acoes": [a for a in estado.plano_5w2h if a["meta"] == o["meta"]],
            "tarefas": [t for t in estado.plano_semanal if t["meta_relacionada"] in origens],
        })
    capacidade = indicadores.capacidade_semanal(estado.voluntarias)
    texto_horas = respostas.get("horas", "")
    numeros = re.findall(r"\d+", texto_horas)
    informada = float(numeros[0]) if numeros and "varia" not in texto_horas.lower() else None
    aviso_horas = None
    if informada is None:
        aviso_horas = (f"Não deu para saber as horas pela resposta. O cadastro mostra {capacidade:.0f} h/semana "
                       f"de {len(indicadores.voluntarias_ativas(estado.voluntarias))} voluntárias ativas.")
    elif abs(informada - capacidade) > 0.2 * capacidade:
        aviso_horas = (f"Você estimou {informada:.0f} h/semana, mas o cadastro mostra {capacidade:.0f} h. "
                       "Vamos planejar com o número do cadastro e revisar as horas de cada voluntária.")
    return {"missao": missao, "visao": visao, "objetivos": objetivos, "resultado": _limpar(respostas.get("resultado", "")),
            "capacidade": capacidade, "aviso_horas": aviso_horas, "status": "rascunho"}
