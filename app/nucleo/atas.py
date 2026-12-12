"""Transforma a transcrição de um áudio de reunião em ata com responsáveis e prazos.

No protótipo, a "transcrição" vem de áudios SINTÉTICOS (dados/audios_reuniao_sinteticos.json)
e a extração é feita por regras (expressões regulares). Na versão real, a transcrição
seria feita por um modelo de voz e a extração por um LLM com saída em JSON validado
(ver README, seção "Aplicação real"). O contrato de saída é o mesmo.
"""
import re
import unicodedata
from datetime import date

from .dados import HOJE

PADRAO_COM_DONO = re.compile(
    r"^(?P<tarefa>.+?)\s+fica com\s+(?P<resp>[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wáéíóúâêôãõç]+)"
    r"(?:\s+até\s+(?P<prazo>\d{1,2}/\d{1,2}))?",
    re.IGNORECASE,
)
PADRAO_SEM_DONO = re.compile(
    r"^(?P<tarefa>.+?)[,]?\s+(?:ninguém ficou responsável|ninguém pegou|sem responsável|quem fica\??)",
    re.IGNORECASE,
)
PADRAO_GASTO = re.compile(r"(?:r\$\s*)?(?P<valor>\d+(?:[.,]\d{1,2})?)\s*(?:reais|real|conto)?", re.IGNORECASE)


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def _prazo(texto, hoje=HOJE):
    """'25/11' -> date. Meses bem anteriores ao mês atual são tratados como do ano seguinte."""
    if not texto:
        return None
    dia, mes = (int(x) for x in texto.split("/"))
    ano = hoje.year + 1 if mes < hoje.month - 6 else hoje.year
    return date(ano, mes, dia)


def frases(transcricao):
    return [f.strip() for f in re.split(r"(?<=[.!?])\s+", transcricao) if f.strip()]


def _limpar_tarefa(tarefa):
    tarefa = re.sub(r"^(e|ah,?|então,?|o|a|os|as)\s+", "", tarefa.strip(), flags=re.IGNORECASE)
    return tarefa[:1].upper() + tarefa[1:]


def extrair_ata(transcricao, hoje=HOJE):
    """Retorna {'encaminhamentos': [...], 'gastos_citados': [...]}.

    Cada encaminhamento: {'tarefa', 'responsavel' (ou None), 'prazo' (date ou None)}.
    """
    encaminhamentos, gastos = [], []
    for f in frases(transcricao):
        f_limpa = f.rstrip(".!")
        m = PADRAO_COM_DONO.search(f_limpa)
        if m:
            encaminhamentos.append({
                "tarefa": _limpar_tarefa(m.group("tarefa")),
                "responsavel": m.group("resp"),
                "prazo": _prazo(m.group("prazo"), hoje),
            })
            continue
        m = PADRAO_SEM_DONO.search(f_limpa)
        if m:
            encaminhamentos.append({"tarefa": _limpar_tarefa(m.group("tarefa")),
                                    "responsavel": None, "prazo": None})
            continue
        if "gast" in _sem_acento(f) or "reais" in _sem_acento(f):
            g = PADRAO_GASTO.search(f.replace("R$", "r$"))
            if g:
                gastos.append({"frase": f, "valor": float(g.group("valor").replace(",", "."))})
    return {"encaminhamentos": encaminhamentos, "gastos_citados": gastos}


def verificar_ata(ata, voluntarias, hoje=HOJE):
    """Gera alertas para o que não é compatível (RN-03, RN-04, RN-08)."""
    from .riscos import Alerta  # import local para evitar ciclo

    por_primeiro_nome = {}
    for v in voluntarias:
        por_primeiro_nome.setdefault(_sem_acento(v["nome"].split()[0]), v)
    alertas = []
    for e in ata["encaminhamentos"]:
        if not e["responsavel"]:
            alertas.append(Alerta("alta", f"Sem responsável: {e['tarefa']}",
                                  "Foi decidido na reunião, mas ninguém ficou de fazer.",
                                  f"Responda com o nome de quem assume. Ex.: '{e['tarefa'].split()[0].lower()}: Gabriela'.", "ata (áudio)"))
            continue
        if e["prazo"] and e["prazo"] < hoje:
            dias = (hoje - e["prazo"]).days
            alertas.append(Alerta("alta", f"Prazo já vencido: {e['tarefa']}",
                                  f"O prazo citado ({e['prazo']:%d/%m}) passou há {dias} dias.",
                                  "Confirme com a responsável uma nova data realista.", "ata (áudio)"))
        if not e["prazo"]:
            alertas.append(Alerta("media", f"Sem prazo: {e['tarefa']}",
                                  f"{e['responsavel']} ficou responsável, mas sem data.",
                                  "Defina uma data para a tarefa não ser esquecida.", "ata (áudio)"))
        v = por_primeiro_nome.get(_sem_acento(e["responsavel"]))
        if v is None:
            alertas.append(Alerta("media", f"Pessoa não cadastrada: {e['responsavel']}",
                                  f"'{e['responsavel']}' não está na lista de voluntárias.",
                                  "Cadastre a pessoa ou escolha outra responsável.", "ata (áudio)"))
        elif v["ativa"].strip().lower() != "sim":
            alertas.append(Alerta("alta", f"Voluntária inativa: {v['nome']}",
                                  f"{v['nome']} está como inativa (0 h/semana) e recebeu: {e['tarefa']}.",
                                  "Passe a tarefa para alguém ativo com a mesma habilidade.", "ata (áudio)"))
    for g in ata["gastos_citados"]:
        alertas.append(Alerta("baixa", f"Gasto previsto: R$ {g['valor']:.0f}",
                              f"Citado na reunião: \"{g['frase']}\"",
                              "Registre o gasto quando ele acontecer para atualizar a transparência.", "ata (áudio)"))
    return alertas
