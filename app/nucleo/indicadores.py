"""Linha de base de atendimentos e capacidade da equipe (regras determinísticas)."""
from collections import defaultdict

from .dados import numero

# Projeto financeiro -> programa nos relatórios de atendimento
PROGRAMA_DO_PROJETO = {
    "Oficina de costura": "Oficinas de capacitação",
    "Roda de conversa": "Roda de conversa",
    "Feira solidária": "Feira solidária",
}


def atendimentos_por_programa(atendimentos):
    """{programa: [(mes, valor ou None), ...]}"""
    saida = defaultdict(list)
    for l in atendimentos:
        saida[l["programa"]].append((l["mes"], numero(l["mulheres_atendidas"])))
    return dict(saida)


def linha_base(atendimentos, programa):
    """Média mensal considerando só meses com registro (RN-02)."""
    valores = [v for _, v in atendimentos_por_programa(atendimentos).get(programa, []) if v is not None]
    return round(sum(valores) / len(valores), 1) if valores else None


def total_atendido(atendimentos, programa):
    return sum(v for _, v in atendimentos_por_programa(atendimentos).get(programa, []) if v is not None)


def meses_sem_registro(atendimentos, programas=("Oficinas de capacitação", "Roda de conversa")):
    return [(l["mes"], l["programa"]) for l in atendimentos
            if l["programa"] in programas and numero(l["mulheres_atendidas"]) is None]


def atendimentos_mensais(atendimentos):
    """{mes: soma de oficinas + rodas + feira registradas}"""
    saida = defaultdict(float)
    for l in atendimentos:
        v = numero(l["mulheres_atendidas"])
        saida[l["mes"]] += v or 0
    return dict(sorted(saida.items()))


def voluntarias_ativas(voluntarias):
    return [v for v in voluntarias if v["ativa"].strip().lower() == "sim"]


def capacidade_semanal(voluntarias):
    """Soma das horas das voluntárias ativas; hora vazia conta 0 (RN-01)."""
    return sum(numero(v["horas_semana_disponiveis"]) or 0 for v in voluntarias_ativas(voluntarias))


def horas_por_pessoa(plano_semanal):
    saida = defaultdict(float)
    for t in plano_semanal:
        if t["responsavel"].strip():
            saida[t["responsavel"].strip()] += float(t["horas"])
    return dict(saida)


def ocupacao(voluntarias, plano_semanal):
    demanda = sum(float(t["horas"]) for t in plano_semanal)
    cap = capacidade_semanal(voluntarias)
    return {"demanda": demanda, "capacidade": cap,
            "percentual": round(100 * demanda / cap, 1) if cap else None}


def habilidades(voluntarias):
    """{habilidade: [nomes das ativas]}"""
    saida = defaultdict(list)
    for v in voluntarias_ativas(voluntarias):
        for h in v["habilidades"].split(";"):
            if h.strip():
                saida[h.strip()].append(v["nome"])
    return dict(saida)


def substitutas(voluntarias, nome, plano_semanal=()):
    """Voluntárias ativas que compartilham habilidade com `nome`, com mais horas livres primeiro."""
    alvo = next((v for v in voluntarias if v["nome"].split()[0].lower() == nome.split()[0].lower()), None)
    if not alvo:
        return []
    hab = {h.strip() for h in alvo["habilidades"].split(";")}
    usadas = horas_por_pessoa(plano_semanal)
    candidatas = []
    for v in voluntarias_ativas(voluntarias):
        if v["nome"] == alvo["nome"]:
            continue
        comuns = hab & {h.strip() for h in v["habilidades"].split(";")}
        livres = (numero(v["horas_semana_disponiveis"]) or 0) - usadas.get(v["nome"], 0)
        if comuns and livres > 0:
            candidatas.append((livres, v["nome"], sorted(comuns)))
    candidatas.sort(reverse=True)
    return [{"nome": n, "horas_livres": h, "habilidades": c} for h, n, c in candidatas]
