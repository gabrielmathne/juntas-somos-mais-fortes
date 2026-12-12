"""Regras financeiras e de transparência (determinísticas, sem IA)."""
from collections import defaultdict

from .indicadores import PROGRAMA_DO_PROJETO, total_atendido


def totais(lancamentos):
    entradas = sum(l["valor"] for l in lancamentos if l["tipo"] == "entrada")
    saidas = sum(l["valor"] for l in lancamentos if l["tipo"] == "saida")
    return {"entradas": entradas, "saidas": saidas, "saldo": entradas - saidas}


def gasto_por_projeto(lancamentos):
    saida = defaultdict(float)
    for l in lancamentos:
        if l["tipo"] == "saida":
            saida[l["projeto"]] += l["valor"]
    return dict(sorted(saida.items(), key=lambda kv: -kv[1]))


def gasto_por_categoria(lancamentos):
    saida = defaultdict(float)
    for l in lancamentos:
        if l["tipo"] == "saida":
            saida[l["categoria"]] += l["valor"]
    return dict(sorted(saida.items(), key=lambda kv: -kv[1]))


def entradas_por_origem(lancamentos):
    saida = defaultdict(float)
    for l in lancamentos:
        if l["tipo"] == "entrada":
            saida[l["categoria"]] += l["valor"]
    return dict(sorted(saida.items(), key=lambda kv: -kv[1]))


def cada_100_reais(lancamentos):
    """Para onde vai cada R$ 100 gastos (RN-06). A soma é sempre 100."""
    por_projeto = gasto_por_projeto(lancamentos)
    total = sum(por_projeto.values())
    if not total:
        return {}
    return {p: round(100 * v / total, 2) for p, v in por_projeto.items()}


def custo_por_pessoa(lancamentos, atendimentos, palestras=()):
    """Custo do projeto dividido pelas pessoas atendidas registradas (RN-05)."""
    gastos = gasto_por_projeto(lancamentos)
    saida = {}
    for projeto, valor in gastos.items():
        if projeto in PROGRAMA_DO_PROJETO:
            pessoas = total_atendido(atendimentos, PROGRAMA_DO_PROJETO[projeto])
        elif projeto == "Palestras de inclusão":
            pessoas = sum(int(p["participantes"]) for p in palestras if p["participantes"].strip())
        else:
            continue
        saida[projeto] = {"gasto": valor, "pessoas": pessoas,
                          "por_pessoa": round(valor / pessoas, 2) if pessoas else None}
    return saida


def situacao_orcamento(lancamentos, orcamento):
    gastos = gasto_por_projeto(lancamentos)
    saida = {}
    for projeto, previsto in orcamento.items():
        g = gastos.get(projeto, 0.0)
        saida[projeto] = {"orcado": previsto, "gasto": g, "percentual": round(100 * g / previsto, 1)}
    return saida


def mensal(lancamentos):
    """{mes: {'entrada': x, 'saida': y}}"""
    saida = defaultdict(lambda: {"entrada": 0.0, "saida": 0.0})
    for l in lancamentos:
        saida[l["data"][:7]][l["tipo"]] += l["valor"]
    return dict(sorted(saida.items()))


def pct(valor):
    """Percentual no formato brasileiro: 96,8 · 50."""
    return f"{valor:.1f}".replace(".0", "").replace(".", ",") if valor is not None else "?"


def brl(valor):
    s = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"
