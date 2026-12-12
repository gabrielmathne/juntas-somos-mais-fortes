"""Catálogo de riscos: regras objetivas que geram alertas com sugestão de ação."""
from dataclasses import dataclass
from datetime import date

from . import financeiro, indicadores
from .dados import HOJE, numero

ORDEM = {"alta": 0, "media": 1, "baixa": 2}
LIMITE_OCUPACAO = 80.0  # % da capacidade semanal (RN-07)
LIMITE_META = 2.0       # meta > 2x a linha de base é irrealista (RN-09)


@dataclass
class Alerta:
    gravidade: str  # alta | media | baixa
    titulo: str
    detalhe: str
    sugestao: str
    origem: str

    def para_whatsapp(self):
        icone = {"alta": "[URGENTE]", "media": "[ATENÇÃO]", "baixa": "[ACOMPANHAR]"}[self.gravidade]
        return f"{icone} *{self.titulo}*\n{self.detalhe}\nO que fazer: {self.sugestao}"


def riscos_iniciativas(iniciativas, hoje=HOJE):
    alertas = []
    for i in iniciativas:
        status = i["status"].strip()
        prazo = i["prazo_ou_frequencia"].strip()
        resp = i["responsavel"].strip()
        if status == "Concluída":
            continue
        if len(prazo) == 10 and prazo[4] == "-":
            d = date.fromisoformat(prazo)
            if d < hoje:
                alertas.append(Alerta("alta", f"Atrasada: {i['iniciativa']}",
                                      f"Prazo era {d:%d/%m/%Y} ({(hoje - d).days} dias de atraso). Responsável: {resp or 'ninguém'}.",
                                      "Combine nova data ou redistribua para quem tem horas livres.", "iniciativas"))
        if status == "Parada":
            alertas.append(Alerta("alta", f"Parada: {i['iniciativa']}",
                                  "Iniciativa parada e sem responsável." if not resp else "Iniciativa parada.",
                                  "Defina uma responsável e um primeiro passo para esta semana.", "iniciativas"))
        elif not resp and status in ("Não iniciada", "Ideia"):
            alertas.append(Alerta("media", f"Sem responsável: {i['iniciativa']}",
                                  f"Status '{status}' e ninguém responsável.",
                                  "Leve para a próxima reunião e saia com um nome e uma data.", "iniciativas"))
        if "pendente" in i["observacao"].lower():
            alertas.append(Alerta("alta", f"Pendência externa: {i['iniciativa']}",
                                  i["observacao"].capitalize() + ".",
                                  "Ligue hoje para o órgão responsável e registre o retorno.", "iniciativas"))
    return alertas


SINAIS_SEM_DONO = ("sem responsável", "ninguém ficou", "quem?", "sem prazo")


def riscos_atas(atas):
    alertas = []
    for a in atas:
        for enc in a["encaminhamentos"].split(";"):
            enc_l = enc.lower()
            if any(s in enc_l for s in SINAIS_SEM_DONO):
                alertas.append(Alerta("media", f"Encaminhamento solto ({a['data']})",
                                      f"\"{enc.strip()}\" (reunião sobre {a['pauta'].lower()}).",
                                      "Toda decisão sai da reunião com nome e prazo.", "atas"))
    return alertas


def riscos_equipe(voluntarias, plano_semanal):
    alertas = []
    for v in indicadores.voluntarias_ativas(voluntarias):
        if numero(v["horas_semana_disponiveis"]) is None:
            alertas.append(Alerta("baixa", f"Horas não informadas: {v['nome']}",
                                  "Ela está ativa, mas sem horas registradas. A capacidade fica subestimada.",
                                  "Pergunte pelo WhatsApp quantas horas ela tem por semana.", "voluntárias"))
    for hab, nomes in indicadores.habilidades(voluntarias).items():
        if len(nomes) == 1:
            alertas.append(Alerta("media", f"Só uma pessoa sabe: {hab}",
                                  f"Apenas {nomes[0]} tem a habilidade '{hab}'.",
                                  "Inclua essa habilidade na busca da lista reserva.", "voluntárias"))
    disponivel = {v["nome"]: numero(v["horas_semana_disponiveis"]) or 0 for v in voluntarias}
    for nome, horas in indicadores.horas_por_pessoa(plano_semanal).items():
        if horas > disponivel.get(nome, 0):
            alertas.append(Alerta("alta", f"Sobrecarga: {nome}",
                                  f"{horas:.0f} h de tarefas na semana para {disponivel.get(nome, 0):.0f} h disponíveis.",
                                  "Passe uma tarefa para outra voluntária com a mesma habilidade.", "plano semanal"))
    for t in plano_semanal:
        if not t["responsavel"].strip():
            alertas.append(Alerta("alta", f"Tarefa sem responsável: {t['tarefa']}",
                                  f"Prevista para {date.fromisoformat(t['dia']):%d/%m}.",
                                  "Escolha alguém com horas livres na semana.", "plano semanal"))
    oc = indicadores.ocupacao(voluntarias, plano_semanal)
    if oc["percentual"] is not None and oc["percentual"] > LIMITE_OCUPACAO:
        alertas.append(Alerta("alta", "Equipe no limite",
                              f"A semana exige {oc['demanda']:.0f} h de {oc['capacidade']:.0f} h ({financeiro.pct(oc['percentual'])}%).",
                              "Acione a lista reserva ou adie tarefas não urgentes.", "capacidade"))
    return alertas


def riscos_financeiros(lancamentos, orcamento):
    alertas = []
    for projeto, s in financeiro.situacao_orcamento(lancamentos, orcamento).items():
        if s["percentual"] > 100:
            alertas.append(Alerta("alta", f"Orçamento estourado: {projeto}",
                                  f"Gasto {financeiro.brl(s['gasto'])} de {financeiro.brl(s['orcado'])} ({financeiro.pct(s['percentual'])}%).",
                                  "Avise as apoiadoras e revise os próximos gastos do projeto.", "financeiro"))
        elif s["percentual"] >= 90:
            alertas.append(Alerta("media", f"Orçamento quase no fim: {projeto}",
                                  f"Gasto {financeiro.brl(s['gasto'])} de {financeiro.brl(s['orcado'])} ({financeiro.pct(s['percentual'])}%).",
                                  "Segure gastos não essenciais deste projeto.", "financeiro"))
    return alertas


def riscos_dados_e_metas(atendimentos, metas_rascunho):
    alertas = []
    for mes, programa in indicadores.meses_sem_registro(atendimentos):
        alertas.append(Alerta("baixa", f"Dado não registrado: {programa} em {mes}",
                              "Sem esse número a linha de base fica menos confiável.",
                              "Registre os atendimentos logo após cada atividade.", "atendimentos"))
    base = (indicadores.linha_base(atendimentos, "Oficinas de capacitação") or 0) + \
           (indicadores.linha_base(atendimentos, "Roda de conversa") or 0)
    for m in metas_rascunho:
        texto = m["meta_como_escrita"]
        numeros = [int(t) for t in texto.split() if t.isdigit()]
        if m["area"] == "Atendimento" and numeros and base and numeros[0] > LIMITE_META * base:
            alertas.append(Alerta("media", f"Meta irrealista: {texto}",
                                  f"A base atual é ~{base:.0f} atendimentos/mês; a meta pede {numeros[0] / base:.1f}x isso.",
                                  f"Sugestão: começar com ~{round(base * 1.5 / 5) * 5:.0f}/mês. A decisão é da ONG.", "metas"))
    return alertas


def todos(estado, hoje=HOJE):
    alertas = (riscos_iniciativas(estado.iniciativas, hoje)
               + riscos_equipe(estado.voluntarias, estado.plano_semanal)
               + riscos_financeiros(estado.lancamentos, estado.orcamento)
               + riscos_atas(estado.atas)
               + riscos_dados_e_metas(estado.atendimentos, estado.metas_rascunho))
    return sorted(alertas, key=lambda a: ORDEM[a.gravidade])
