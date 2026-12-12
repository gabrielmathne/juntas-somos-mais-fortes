"""WhatsApp SIMULADO: o coração do sistema.

Cada público conversa com o mesmo número da ONG. O bot entende mensagens simples
(por regras, no protótipo) e devolve a informação certa para cada pessoa.
Na versão real, as mensagens chegariam pela WhatsApp Business Cloud API (webhook)
e a interpretação seria feita por um LLM; ver README, "Aplicação real".
"""
import re
import unicodedata
from datetime import datetime

from . import atas, financeiro, indicadores, planejamento, riscos
from .dados import HOJE, PROXIMA_REUNIAO

PERSONAS = {
    "coordenadora": "Coordenadora (Célia)",
    "voluntaria": "Voluntária (Bianca Lima)",
    "mae": "Mãe atendida (contato sintético)",
    "doador": "Doador(a) (contato sintético)",
}

PROJETO_POR_PALAVRA = [
    (("tecido", "costura", "oficina", "linha", "aviamento"), "Oficina de costura"),
    (("feira", "barraca", "tenda", "cartaz"), "Feira solidária"),
    (("roda", "conversa"), "Roda de conversa"),
    (("palestra", "inclusao", "inclusão"), "Palestras de inclusão"),
]
CATEGORIA_POR_PALAVRA = [
    (("tecido", "material", "linha", "aviamento"), "material"),
    (("lanche", "comida", "cafe", "agua"), "lanche"),
    (("transporte", "uber", "onibus", "frete"), "transporte"),
    (("cartaz", "divulga", "panfleto"), "divulgação"),
    (("barraca", "tenda", "som", "estrutura"), "estrutura"),
]
TEMA_POR_PALAVRA = [
    (("barulho", "crise", "agitad", "sensorial", "mercado"), "sobrecarga sensorial"),
    (("escola", "professor"), "escola e inclusão"),
    (("rotina", "mudanca"), "rotina"),
    (("cansad", "mae", "sozinha", "descanso"), "autocuidado"),
]


def _norm(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def _classificar(texto, tabela, padrao):
    t = _norm(texto)
    for palavras, valor in tabela:
        if any(_norm(p) in t for p in palavras):
            return valor
    return padrao


def _valor(texto):
    m = re.search(r"(\d+(?:[.,]\d{1,2})?)", texto)
    return float(m.group(1).replace(",", ".")) if m else None


SAUDACAO = re.compile(r"^\s*(oi+|ol[aá]|bom dia|boa tarde|boa noite|tudo bem)[\s!?.,]*$", re.IGNORECASE)

class WhatsAppSimulado:
    def __init__(self, estado):
        self.estado = estado
        self.conversas = {p: [] for p in PERSONAS}
        self.pendentes_sem_dono = []
        self.etapa_plano = None
        self.respostas_plano = {}
        if not estado.planejamento:
            estado.planejamento = planejamento.gerar_matriz(
                planejamento.respostas_da_entrevista(estado.entrevista), estado)
            estado.planejamento["origem"] = "entrevista"
        boas_vindas = {
            "coordenadora": "Oi, Célia! Sou o assistente da Juntas. Escreva *planejar* para montarmos juntas o plano de 2027 "
                            "com 5 perguntas simples. Também posso receber o áudio da reunião, registrar gastos "
                            "(ex.: 'gastei 120 em lanche da roda') ou mandar 'alertas', 'resumo' e 'pauta'.",
            "voluntaria": "Oi, Bianca! Aqui você recebe suas tarefas. Responda 'minhas tarefas', 'feito' ou 'não vou poder'.",
            "mae": "Oi! Aqui é a Juntas Somos Mais Fortes. Pode mandar sua dúvida que ela vai para a próxima reunião "
                   "e vira tema das nossas palestras. Não precisa mandar documento nenhum.",
            "doador": "Olá! Obrigada por apoiar a Juntas. Digite 'relatório' para ver onde cada real foi aplicado.",
        }
        for p, msg in boas_vindas.items():
            self._bot(p, msg)

    # ----------------------------------------------------------------- util
    def _registrar(self, persona, de, texto):
        self.conversas[persona].append({"de": de, "texto": texto, "hora": datetime.now().strftime("%H:%M")})

    def _bot(self, persona, texto):
        self._registrar(persona, "bot", texto)
        return texto

    def notificar_coordenadora(self, texto):
        self.estado.notificacoes.append(texto)
        return self._bot("coordenadora", "Aviso: " + texto)

    # ----------------------------------------------------------- entrada
    def receber(self, persona, texto="", audio_id=None):
        if persona not in PERSONAS:
            raise ValueError(f"persona desconhecida: {persona}")
        if audio_id:
            self._registrar(persona, "pessoa", "[áudio]")
        else:
            self._registrar(persona, "pessoa", texto)
        return getattr(self, f"_{persona}")(texto, audio_id)

    # ------------------------------------------------------ coordenadora
    def _coordenadora(self, texto, audio_id):
        if audio_id:
            return self._audio_reuniao(audio_id)
        t = _norm(texto)
        if self.etapa_plano is not None:
            return self._responder_plano(texto)
        if t.strip() in ("planejar", "planejamento", "plano"):
            return self._iniciar_plano()
        if t.strip() == "aprovar" and self.estado.planejamento.get("status") == "rascunho":
            self.estado.planejamento["status"] = "aprovado"
            return self._bot("coordenadora", "Plano aprovado! Ele já está no painel, aba *Planejamento*. "
                                             "Toda segunda eu mando as tarefas da semana para cada voluntária.")
        atribuicao = re.match(r"^(.+?)\s*:\s*([a-zà-ú]+)\s*$", texto.strip(), re.IGNORECASE)
        if atribuicao and self.pendentes_sem_dono:
            return self._atribuir(atribuicao.group(1), atribuicao.group(2))
        if any(p in t for p in ("gastei", "paguei", "comprei")) and _valor(texto):
            return self._lancar(texto, "saida")
        if any(p in t for p in ("recebi", "doaram", "doacao de", "entrou")) and _valor(texto):
            return self._lancar(texto, "entrada")
        if "alerta" in t:
            return self._alertas()
        if "resumo" in t:
            return self._bot("coordenadora", self.resumo_semana())
        if "pauta" in t:
            return self._bot("coordenadora", self.pauta())
        return self._bot("coordenadora", "Posso ajudar com: 'planejar' · áudio da reunião · 'gastei 50 em lanche da roda' · "
                                         "'recebi 300 de doação' · 'alertas' · 'resumo' · 'pauta'.")

    def _iniciar_plano(self):
        self.etapa_plano, self.respostas_plano = 0, {}
        self._bot("coordenadora", "Vamos montar o plano de 2027 juntas! São 5 perguntas rápidas. "
                                  "Pode responder por escrito ou por áudio, do seu jeito.")
        return self._bot("coordenadora", planejamento.PERGUNTAS[0][1])

    def sugestao_plano(self):
        """Resposta sugerida para a pergunta atual (vinda da entrevista sintética), para a demo."""
        if self.etapa_plano is None:
            return None
        chave = planejamento.PERGUNTAS[self.etapa_plano][0]
        if chave == "horas":
            return "Acho que umas 30 horas por semana"
        return planejamento.respostas_da_entrevista(self.estado.entrevista)[chave]

    def _responder_plano(self, texto):
        if _norm(texto).strip() == "cancelar":
            self.etapa_plano = None
            return self._bot("coordenadora", "Tudo bem, paramos por aqui. É só escrever *planejar* para recomeçar.")
        chave = planejamento.PERGUNTAS[self.etapa_plano][0]
        self.respostas_plano[chave] = texto
        self.etapa_plano += 1
        if self.etapa_plano < len(planejamento.PERGUNTAS):
            return self._bot("coordenadora", planejamento.PERGUNTAS[self.etapa_plano][1])
        self.etapa_plano = None
        m = planejamento.gerar_matriz(self.respostas_plano, self.estado)
        m["origem"] = "whatsapp"
        self.estado.planejamento = m
        linhas = ["*Seu plano de 2027 (rascunho)*", "", f"*Missão:* {m['missao']}", f"*Visão:* {m['visao']}", "",
                  "*Objetivos e metas:*"]
        for i, o in enumerate(m["objetivos"], 1):
            meta = o["meta"]["meta_smart"] if o["meta"] else "meta a definir"
            linhas.append(f"{i}. {o['objetivo']}\n   Meta: {meta}")
        self._bot("coordenadora", "\n".join(linhas))
        if m["aviso_horas"]:
            self._bot("coordenadora", "Atenção: " + m["aviso_horas"])
        return self._bot("coordenadora", "Está bom assim? Responda *aprovar* ou me diga o que mudar. "
                                         "O plano completo, com ações e tarefas, está no painel (aba Planejamento).")

    def _audio_reuniao(self, audio_id):
        audio = next((a for a in self.estado.audios if a["id"] == audio_id), None)
        if not audio:
            return self._bot("coordenadora", "Não encontrei esse áudio.")
        ata = atas.extrair_ata(audio["transcricao"])
        alertas = atas.verificar_ata(ata, self.estado.voluntarias)
        self.estado.atas_whatsapp.append({"audio": audio, "ata": ata, "alertas": alertas})
        self.pendentes_sem_dono = [e for e in ata["encaminhamentos"] if not e["responsavel"]]
        linhas = [f"*Transcrevi o áudio ({audio['duracao']}).* Entendi {len(ata['encaminhamentos'])} decisões:"]
        for e in ata["encaminhamentos"]:
            quem = e["responsavel"] or "*ninguém*"
            prazo = f" até {e['prazo']:%d/%m}" if e["prazo"] else ""
            linhas.append(f"• {e['tarefa']}: {quem}{prazo}")
        self._bot("coordenadora", "\n".join(linhas))
        if alertas:
            self._bot("coordenadora", "*Encontrei pontos que não batem:*\n\n" +
                      "\n\n".join(a.para_whatsapp() for a in alertas))
        if self.pendentes_sem_dono:
            exemplo = self.pendentes_sem_dono[0]["tarefa"].split()[0].lower()
            return self._bot("coordenadora", f"Quem assume? Responda assim: *{exemplo}: Nome*")
        return self._bot("coordenadora", "Ata salva no painel.")

    def _atribuir(self, trecho, nome):
        alvo = next((e for e in self.pendentes_sem_dono if _norm(trecho) in _norm(e["tarefa"])), None)
        if not alvo:
            return self._bot("coordenadora", "Não achei essa tarefa entre as pendentes.")
        vol = next((v for v in indicadores.voluntarias_ativas(self.estado.voluntarias)
                    if _norm(v["nome"].split()[0]) == _norm(nome)), None)
        if not vol:
            return self._bot("coordenadora", f"{nome.title()} não está entre as voluntárias ativas. Escolha outra pessoa.")
        alvo["responsavel"] = vol["nome"].split()[0]
        self.pendentes_sem_dono.remove(alvo)
        msg = f"{alvo['tarefa']} agora é com {vol['nome']}. Vou mandar o lembrete para ela."
        if self.pendentes_sem_dono:
            msg += f"\nAinda falta: {', '.join(e['tarefa'] for e in self.pendentes_sem_dono)}."
        return self._bot("coordenadora", msg)

    def _lancar(self, texto, tipo):
        valor = _valor(texto)
        projeto = _classificar(texto, PROJETO_POR_PALAVRA, "Administrativo" if tipo == "saida" else "Geral")
        categoria = _classificar(texto, CATEGORIA_POR_PALAVRA, "outros") if tipo == "saida" else "doação pessoa física"
        self.estado.lancamentos.append({"data": HOJE.isoformat(), "tipo": tipo, "projeto": projeto,
                                        "categoria": categoria, "descricao": f"Via WhatsApp: {texto}",
                                        "valor": valor})
        if tipo == "entrada":
            return self._bot("coordenadora", f"Entrada de {financeiro.brl(valor)} registrada. "
                                             "O painel de transparência já foi atualizado.")
        s = financeiro.situacao_orcamento(self.estado.lancamentos, self.estado.orcamento).get(projeto)
        msg = f"Gasto de {financeiro.brl(valor)} registrado em *{projeto}* ({categoria})."
        if s:
            msg += f"\nO projeto já usou {financeiro.pct(s['percentual'])}% do orçamento do ano ({financeiro.brl(s['gasto'])} de {financeiro.brl(s['orcado'])})."
        self._bot("coordenadora", msg)
        for a in riscos.riscos_financeiros(self.estado.lancamentos, self.estado.orcamento):
            if projeto in a.titulo and a.gravidade == "alta":
                return self._bot("coordenadora", a.para_whatsapp())
        return msg

    def _alertas(self):
        todos = riscos.todos(self.estado)
        altos = [a for a in todos if a.gravidade == "alta"]
        cabeca = f"Hoje há {len(todos)} alertas, {len(altos)} urgentes. Os mais importantes:\n\n"
        return self._bot("coordenadora", cabeca + "\n\n".join(a.para_whatsapp() for a in altos[:5]))

    def resumo_semana(self):
        oc = indicadores.ocupacao(self.estado.voluntarias, self.estado.plano_semanal)
        tot = financeiro.totais(self.estado.lancamentos)
        altos = [a for a in riscos.todos(self.estado) if a.gravidade == "alta"]
        return (f"*Resumo da semana*\n"
                f"• {len(self.estado.plano_semanal)} tarefas, {oc['demanda']:.0f} h de {oc['capacidade']:.0f} h da equipe ({financeiro.pct(oc['percentual'])}%)\n"
                f"• Saldo do ano: {financeiro.brl(tot['saldo'])}\n"
                f"• {len(altos)} alertas urgentes · {len(self.estado.duvidas)} dúvidas das mães na pauta\n"
                f"• Próxima reunião: {PROXIMA_REUNIAO:%d/%m}")

    def pauta(self):
        linhas = [f"*Pauta da reunião de {PROXIMA_REUNIAO:%d/%m}*", "", "*Dúvidas das mães (anônimas):*"]
        linhas += [f"• [{d['tema']}] {d['duvida']}" for d in self.estado.duvidas]
        soltos = [a for a in riscos.todos(self.estado) if "responsável" in a.titulo.lower()]
        if soltos:
            linhas += ["", "*Precisa de responsável:*"] + [f"• {a.titulo.split(': ', 1)[-1]}" for a in soltos]
        return "\n".join(linhas)

    # --------------------------------------------------------- voluntária
    def _voluntaria(self, texto, audio_id):
        t = _norm(texto)
        nome = "Bianca Lima"
        minhas = [x for x in self.estado.plano_semanal if x["responsavel"] == nome]
        if "nao vou poder" in t or "nao posso" in t or "nao consigo" in t:
            self.estado.ausencias.append(nome)
            subs = indicadores.substitutas(self.estado.voluntarias, nome, self.estado.plano_semanal)[:2]
            sugestao = " ou ".join(f"{s['nome']} ({s['horas_livres']:.0f} h livres)" for s in subs) or "ninguém disponível"
            tarefas = ", ".join(x["tarefa"] for x in minhas) or "tarefas da semana"
            self.notificar_coordenadora(f"{nome} avisou que não vai poder esta semana ({tarefas}). "
                                        f"Sugestão de substituta: {sugestao}.")
            return self._bot("voluntaria", "Tudo bem, obrigada por avisar com antecedência! "
                                           "Já avisei a coordenação para alguém cobrir.")
        if "feito" in t or "conclu" in t:
            for x in minhas:
                x["status"] = "concluído"
            return self._bot("voluntaria", "Que ótimo! Marquei como concluído. Obrigada!")
        if not minhas:
            return self._bot("voluntaria", "Você não tem tarefas esta semana.")
        lista = "\n".join(f"• {x['tarefa']}: {x['dia'][8:]}/{x['dia'][5:7]} ({x['horas']} h)" for x in minhas)
        return self._bot("voluntaria", f"Suas tarefas da semana:\n{lista}")

    # --------------------------------------------------------------- mãe
    def _mae(self, texto, audio_id):
        if not texto.strip():
            return self._bot("mae", "Pode escrever sua dúvida.")
        if SAUDACAO.match(texto):
            return self._bot("mae", "Oi! Pode mandar sua dúvida do seu jeito, por escrito ou por áudio. "
                                    "Ela vai para a próxima reunião da equipe, sem o seu nome.")
        tema = _classificar(texto, TEMA_POR_PALAVRA, "outros")
        self.estado.duvidas.append({"data": HOJE.isoformat(), "tema": tema, "duvida": texto, "status": "na pauta"})
        self.notificar_coordenadora(f"Nova dúvida de mãe (anônima) sobre *{tema}*. Já entrou na pauta de {PROXIMA_REUNIAO:%d/%m}.")
        prox = next((p for p in self.estado.palestras if p["status"] == "planejada"), None)
        convite = f"\n\nPróxima palestra: *{prox['tema']}* em {prox['data'][8:]}/{prox['data'][5:7]}. Você é muito bem-vinda!" if prox else ""
        return self._bot("mae", "Recebemos sua dúvida, obrigada por confiar na gente. Ela vai para a reunião da equipe "
                                f"e pode virar tema de palestra. Não guardamos seu nome junto com a pergunta.{convite}")

    # ------------------------------------------------------------- doador
    def _doador(self, texto, audio_id):
        t = _norm(texto)
        if "relat" in t or "transpar" in t or "onde" in t:
            return self._bot("doador", self.relatorio_doador())
        if "doar" in t or "pix" in t:
            return self._bot("doador", "Obrigada! Na versão real enviaríamos a chave PIX oficial da ONG. "
                                       "(Protótipo: nenhum dado bancário é usado.)")
        return self._bot("doador", "Digite 'relatório' para ver para onde vai cada real, ou 'doar' para apoiar.")

    def relatorio_doador(self):
        tot = financeiro.totais(self.estado.lancamentos)
        cem = financeiro.cada_100_reais(self.estado.lancamentos)
        cpp = financeiro.custo_por_pessoa(self.estado.lancamentos, self.estado.atendimentos, self.estado.palestras)
        linhas = ["*Relatório de transparência 2026 (dados sintéticos)*",
                  f"Recebemos {financeiro.brl(tot['entradas'])} e aplicamos {financeiro.brl(tot['saidas'])}.", "",
                  "*De cada R$ 100 gastos:*"]
        linhas += [f"• R$ {v:.0f} em {p}" for p, v in cem.items()]
        linhas += ["", "*Quanto custa atender cada pessoa:*"]
        linhas += [f"• {p}: {financeiro.brl(c['por_pessoa'])}" for p, c in cpp.items() if c["por_pessoa"]]
        linhas += ["", "Painel completo: /transparencia"]
        return "\n".join(linhas)
