"""Site da Juntas Somos Mais Fortes (protótipo, dados sintéticos).

Servidor só com a biblioteca padrão do Python: nenhuma dependência, nenhum custo.
Rodar:  python -m app.web   e abrir http://localhost:8000
"""
import html
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .nucleo import dados, financeiro as fin, indicadores as ind, riscos
from .nucleo.dados import HOJE, PROXIMA_REUNIAO
from .nucleo.whatsapp import PERSONAS, WhatsAppSimulado

e = html.escape

CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#2b2233;background:#faf7fc;line-height:1.5}
a{color:#6b2fa3}header{background:#6b2fa3;color:#fff;padding:14px 20px;display:flex;flex-wrap:wrap;gap:16px;align-items:center}
header b{font-size:1.15rem;margin-right:auto}header a{color:#fff;text-decoration:none;font-weight:600;opacity:.9}header a:hover{opacity:1;text-decoration:underline}
.faixa{background:#fff4d6;color:#6a5100;text-align:center;font-size:.85rem;padding:6px}
main{max-width:1080px;margin:0 auto;padding:24px 18px 60px}h1{font-size:1.8rem;margin:.2em 0}h2{margin-top:1.6em;font-size:1.3rem}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.card{background:#fff;border-radius:14px;padding:16px 18px;box-shadow:0 1px 4px #0001}
.kpi{font-size:1.7rem;font-weight:700;color:#6b2fa3}.kpi small{display:block;font-size:.85rem;color:#665;font-weight:400}
.btn{display:inline-block;background:#6b2fa3;color:#fff;border:0;border-radius:999px;padding:12px 22px;font-size:1rem;font-weight:600;text-decoration:none;cursor:pointer}
.btn.zap{background:#1fa855}.btn.claro{background:#efe6f7;color:#4b1f75}
.barra{margin:8px 0}.barra .rot{display:flex;justify-content:space-between;font-size:.92rem}
.barra .trilho{background:#eee3f5;border-radius:8px;height:14px;overflow:hidden}.barra .cheio{background:#8d4fc8;height:100%}
.barra .cheio.alerta{background:#d9822b}.barra .cheio.perigo{background:#c8344a}
.alerta-item{border-left:5px solid #ccc;background:#fff;border-radius:10px;padding:10px 14px;margin:8px 0}
.alerta-item.alta{border-color:#c8344a}.alerta-item.media{border-color:#d9822b}.alerta-item.baixa{border-color:#3d7bd9}
.alerta-item .sug{color:#1d6b3a;font-weight:600}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:10px;overflow:hidden}td,th{padding:8px 10px;border-bottom:1px solid #f0e8f5;text-align:left;font-size:.92rem}th{background:#f3ebf9}
.explica{color:#5a5163;font-size:.95rem}.tag{display:inline-block;background:#efe6f7;border-radius:999px;padding:1px 10px;font-size:.8rem}
form.campos label{display:block;margin:10px 0 4px;font-weight:600}form.campos input,form.campos select,form.campos textarea{width:100%;padding:10px;border:1px solid #d8c9e6;border-radius:10px;font-size:1rem}
.zapwrap{max-width:520px;margin:0 auto;background:#e5ddd5;border-radius:16px;overflow:hidden;box-shadow:0 2px 10px #0002}
.zaptopo{background:#075e54;color:#fff;padding:12px 16px;font-weight:600}.zapmsgs{padding:14px;min-height:380px;max-height:62vh;overflow-y:auto}
.msg{max-width:85%;padding:8px 11px;border-radius:10px;margin:6px 0;white-space:pre-wrap;font-size:.93rem;box-shadow:0 1px 1px #0001}
.msg.bot{background:#fff}.msg.pessoa{background:#dcf8c6;margin-left:auto}.msg .h{display:block;text-align:right;font-size:.7rem;color:#888}
.zapform{display:flex;gap:8px;padding:10px;background:#f0f0f0}.zapform input{flex:1;padding:10px 14px;border-radius:999px;border:0;font-size:1rem}
.zapform button{background:#075e54;color:#fff;border:0;border-radius:999px;padding:0 16px;font-weight:600;cursor:pointer}
.abas{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-bottom:12px}.abas a{padding:6px 12px;border-radius:999px;background:#efe6f7;text-decoration:none;font-size:.9rem}.abas a.on{background:#6b2fa3;color:#fff}
.rapidas{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:12px auto;max-width:620px}.rapidas button{background:#fff;border:1px solid #cbb6de;border-radius:999px;padding:6px 12px;cursor:pointer;font-size:.85rem}
footer{text-align:center;color:#776;font-size:.85rem;padding:20px}
"""

MENU = [("/", "Início"), ("/whatsapp", "WhatsApp"), ("/transparencia", "Transparência"),
        ("/quero-ajudar", "Quero ajudar"), ("/acessibilidade", "Acessibilidade e inclusão"), ("/admin", "Administração")]


def pagina(titulo, corpo):
    menu = "".join(f'<a href="{h}">{t}</a>' for h, t in MENU)
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titulo)} · Juntas Somos Mais Fortes</title>
<style>{CSS}</style></head><body>
<header><b>💜 Juntas Somos Mais Fortes</b>{menu}</header>
<div class="faixa">Protótipo de hackathon · <b>todos os dados são sintéticos (fictícios)</b> · feito com IA (Claude Code)</div>
<main>{corpo}</main>
<footer>Código MIT · Documentação CC BY 4.0 · Hackathon Impacto Social, IA &amp; Gestão de Projetos 2026</footer>
</body></html>"""


def negrito_zap(texto):
    """*texto* (negrito do WhatsApp) -> <b>texto</b>. Recebe texto já escapado."""
    return re.sub(r"\*([^*\n]+)\*", r"<b>\1</b>", texto)


def barra(rotulo, valor, maximo, texto, classe=""):
    pct = 0 if not maximo else min(100, 100 * valor / maximo)
    return (f'<div class="barra"><div class="rot"><span>{e(rotulo)}</span><b>{e(texto)}</b></div>'
            f'<div class="trilho"><div class="cheio {classe}" style="width:{pct:.1f}%"></div></div></div>')


def lista_alertas(alertas):
    if not alertas:
        return "<p>Nenhum alerta. 🎉</p>"
    nomes = {"alta": "Urgente", "media": "Atenção", "baixa": "Para acompanhar"}
    return "".join(
        f'<div class="alerta-item {a.gravidade}"><span class="tag">{nomes[a.gravidade]} · {e(a.origem)}</span> '
        f'<b>{e(a.titulo)}</b><br>{e(a.detalhe)}<br><span class="sug">👉 {e(a.sugestao)}</span></div>'
        for a in alertas)


class App:
    """Estado da aplicação + renderização das páginas (testável sem servidor)."""

    def __init__(self, pasta=dados.PASTA_DADOS):
        self.estado = dados.carregar(pasta)
        self.zap = WhatsAppSimulado(self.estado)

    # ---------------------------------------------------------------- início
    def inicio(self):
        tot = fin.totais(self.estado.lancamentos)
        base = (ind.linha_base(self.estado.atendimentos, "Oficinas de capacitação") or 0) + \
               (ind.linha_base(self.estado.atendimentos, "Roda de conversa") or 0)
        corpo = f"""
<h1>Juntas, nenhuma mãe fica sozinha.</h1>
<p class="explica">Apoiamos mulheres e mães, muitas delas chefes de família e mães de crianças neurodivergentes,
com oficinas de geração de renda, rodas de conversa, palestras de inclusão e a feira solidária. Recife/PE.</p>
<p><a class="btn zap" href="/whatsapp">💬 Falar com a gente no WhatsApp</a>
&nbsp;<a class="btn claro" href="/quero-ajudar">Quero ser voluntária ou doar</a></p>
<p class="explica">O WhatsApp é o nosso canal principal: sem aplicativo, sem senha, do jeito que você já usa.</p>
<div class="grade">
 <div class="card"><div class="kpi">~{base:.0f}<small>atendimentos por mês em oficinas e rodas (2026)</small></div></div>
 <div class="card"><div class="kpi">{fin.brl(tot['saidas'])}<small>aplicados nos projetos em 2026</small></div></div>
 <div class="card"><div class="kpi">{len(ind.voluntarias_ativas(self.estado.voluntarias))}<small>voluntárias ativas</small></div></div>
 <div class="card"><div class="kpi">{sum(1 for p in self.estado.palestras if p['status'] == 'realizada')}<small>palestras de inclusão realizadas</small></div></div>
</div>
<h2>O que fazemos</h2>
<div class="grade">
 <div class="card"><b>🧵 Oficina de costura</b><p class="explica">Toda terça, 14h. Aprender um ofício para gerar renda.</p></div>
 <div class="card"><b>🗣️ Roda de conversa</b><p class="explica">Última sexta do mês. Acolhimento entre mães.</p></div>
 <div class="card"><b>🛍️ Feira solidária</b><p class="explica">Venda do que é produzido nas oficinas.</p></div>
 <div class="card"><b>🤝 Palestras de inclusão</b><p class="explica">Abertas a todas as pessoas. <a href="/acessibilidade">Saiba mais</a>.</p></div>
</div>
<h2>Transparência</h2>
<p>Veja para onde vai cada real doado: <a href="/transparencia">painel de transparência</a>.</p>"""
        return pagina("Início", corpo)

    # --------------------------------------------------------- transparência
    def transparencia(self):
        s = self.estado
        tot = fin.totais(s.lancamentos)
        cem = fin.cada_100_reais(s.lancamentos)
        cpp = fin.custo_por_pessoa(s.lancamentos, s.atendimentos, s.palestras)
        orc = fin.situacao_orcamento(s.lancamentos, s.orcamento)
        ent = fin.entradas_por_origem(s.lancamentos)
        cat = fin.gasto_por_categoria(s.lancamentos)
        mensal = fin.mensal(s.lancamentos)
        atend = ind.atendimentos_mensais(s.atendimentos)
        max_m = max(max(v["entrada"], v["saida"]) for v in mensal.values())
        max_a = max(atend.values())

        cem_html = "".join(barra(p, v, 100, f"R$ {v:.0f}") for p, v in cem.items())
        cpp_html = "".join(
            f"<tr><td>{e(p)}</td><td>{fin.brl(c['gasto'])}</td><td>{c['pessoas']:.0f}</td><td><b>{fin.brl(c['por_pessoa'])}</b></td></tr>"
            for p, c in cpp.items() if c["por_pessoa"])
        orc_html = "".join(
            barra(p, o["gasto"], o["orcado"], f"{fin.brl(o['gasto'])} de {fin.brl(o['orcado'])} ({o['percentual']}%)",
                  "perigo" if o["percentual"] > 100 else "alerta" if o["percentual"] >= 90 else "")
            for p, o in orc.items())
        ent_html = "".join(barra(o.capitalize(), v, tot["entradas"], fin.brl(v)) for o, v in ent.items())
        cat_html = "".join(barra(c.capitalize(), v, tot["saidas"], fin.brl(v)) for c, v in cat.items())
        mes_html = "".join(
            f"<tr><td>{m}</td><td>{fin.brl(v['entrada'])}</td><td>{fin.brl(v['saida'])}</td>"
            f"<td style='width:40%'>{barra('', v['saida'], max_m, '')}</td></tr>" for m, v in mensal.items())
        at_html = "".join(barra(m, v, max_a, f"{v:.0f} atendimentos") for m, v in atend.items())
        metas_html = "".join(
            barra(f"{m['objetivo']}", float(m['linha_base']), float(m['alvo']),
                  f"{m['linha_base']} → meta {m['alvo']} ({m['indicador']})")
            for m in s.metas_smart)
        corpo = f"""
<h1>Transparência: para onde vai cada real</h1>
<p class="explica">Painel aberto, sem login. Mostra só números somados, nunca nomes de mães ou crianças (LGPD).
<b>Valores sintéticos de 2026, criados para o protótipo.</b></p>
<div class="grade">
 <div class="card"><div class="kpi">{fin.brl(tot['entradas'])}<small>recebido em 2026</small></div></div>
 <div class="card"><div class="kpi">{fin.brl(tot['saidas'])}<small>aplicado nos projetos</small></div></div>
 <div class="card"><div class="kpi">{fin.brl(tot['saldo'])}<small>em caixa para os próximos meses</small></div></div>
</div>
<h2>💜 De cada R$ 100 gastos, quanto vai para cada projeto</h2><div class="card">{cem_html}</div>
<h2>👩 Quanto custa atender cada pessoa</h2>
<p class="explica">Gasto do projeto no ano ÷ pessoas atendidas registradas.</p>
<table><tr><th>Projeto</th><th>Gasto no ano</th><th>Pessoas atendidas</th><th>Custo por pessoa</th></tr>{cpp_html}</table>
<h2>📦 Orçamento de cada projeto</h2><p class="explica">Laranja: acima de 90%. Vermelho: passou do previsto.</p><div class="card">{orc_html}</div>
<div class="grade" style="margin-top:14px">
 <div class="card"><h3>De onde vem o dinheiro</h3>{ent_html}</div>
 <div class="card"><h3>Com o que gastamos</h3>{cat_html}</div>
</div>
<h2>🎯 Metas para 2027</h2><div class="card">{metas_html}</div>
<h2>📅 Atendimentos por mês</h2><div class="card">{at_html}<p class="explica">Abril sem registro da roda de conversa. Dezembro inclui estimativa da feira.</p></div>
<h2>🗓️ Entradas e saídas por mês</h2><table><tr><th>Mês</th><th>Entrou</th><th>Saiu</th><th>Saída</th></tr>{mes_html}</table>"""
        return pagina("Transparência", corpo)

    # ---------------------------------------------------------- quero ajudar
    def quero_ajudar(self, enviado=None):
        aviso = ""
        if enviado:
            aviso = (f'<div class="alerta-item baixa"><b>Obrigada, {e(enviado)}! 💜</b> A coordenação já recebeu um aviso '
                     'no WhatsApp e vai falar com você.</div>')
        corpo = f"""
<h1>Quero ajudar</h1>{aviso}
<p class="explica">Deixe só um jeito de falar com você. A coordenação recebe um aviso na hora pelo WhatsApp.
<b>Protótipo: use dados fictícios.</b></p>
<form class="campos card" method="post" action="/quero-ajudar" style="max-width:560px">
<label>Como você quer ajudar?</label>
<select name="tipo"><option value="voluntaria">Quero ser voluntária</option><option value="doador">Quero doar</option></select>
<label>Seu nome (ou apelido)</label><input name="nome" required maxlength="60">
<label>WhatsApp para contato (fictício)</label><input name="contato" required maxlength="30" placeholder="(81) 90000-0000">
<label>O que você sabe fazer ou como quer apoiar? (opcional)</label>
<textarea name="mensagem" rows="3" maxlength="400" placeholder="Ex.: costura, divulgação, 3 horas no sábado..."></textarea>
<p><button class="btn" type="submit">Enviar</button></p></form>"""
        return pagina("Quero ajudar", corpo)

    def registrar_contato(self, tipo, nome, contato, mensagem):
        tipo = "voluntaria" if tipo != "doador" else "doador"
        self.estado.contatos.append({"tipo": tipo, "nome": nome, "contato": contato, "mensagem": mensagem,
                                     "data": HOJE.isoformat()})
        papel = "quer ser voluntária" if tipo == "voluntaria" else "quer doar"
        extra = f" Disse: \"{mensagem}\"." if mensagem else ""
        self.zap.notificar_coordenadora(f"Novo contato pelo site: {nome} {papel}.{extra} Responda em até 48 h.")

    # -------------------------------------------------------- acessibilidade
    def acessibilidade(self):
        pal = "".join(
            f"<tr><td>{p['data'][8:]}/{p['data'][5:7]}/{p['data'][:4]}</td><td>{e(p['tema'])}</td><td>{e(p['formato'])}</td>"
            f"<td>{e(p['status'])}{' · ' + p['participantes'] + ' pessoas' if p['participantes'] else ''}</td></tr>"
            for p in self.estado.palestras)
        corpo = f"""
<h1>Acessibilidade e inclusão</h1>
<p class="explica">Um espaço aberto para <b>qualquer pessoa</b>: mães, familiares, vizinhas, professoras e quem quer aprender a
acolher. <b>Não pedimos laudo, diagnóstico nem dado pessoal.</b> Conteúdo orientativo e geral, preparado para o protótipo;
não substitui o acompanhamento de profissionais de saúde e educação.</p>
<h2>Como ser uma pessoa que acolhe</h2>
<div class="grade">
 <div class="card"><b>🗣️ Fale com respeito</b><p class="explica">Use "pessoa no espectro autista", "criança neurodivergente"
 ou "criança com TEA". Nunca use apelidos ou termos que diminuem. Fale <i>com</i> a pessoa, não <i>sobre</i> ela na frente dela.</p></div>
 <div class="card"><b>🔇 Ambientes mais tranquilos</b><p class="explica">Barulho, luz forte e muita gente podem sobrecarregar.
 Ofereça um canto calmo, diminua o som e dê tempo. Agitação não é "birra" nem "má educação".</p></div>
 <div class="card"><b>📅 Previsibilidade ajuda</b><p class="explica">Avise antes das mudanças de rotina. Explique o que vai
 acontecer com frases curtas e, se possível, com imagens.</p></div>
 <div class="card"><b>🤝 Apoie a mãe também</b><p class="explica">Ofereça ajuda concreta: ficar com outros filhos, acompanhar
 numa consulta, ouvir sem julgar. Quem cuida também precisa de cuidado.</p></div>
 <div class="card"><b>🏫 Na escola</b><p class="explica">A inclusão é um direito. A família pode conversar com a escola sobre
 adaptações. Leve suas dúvidas para a nossa palestra sobre escola e inclusão.</p></div>
 <div class="card"><b>❓ Na dúvida, pergunte</b><p class="explica">Cada pessoa é única. Pergunte à família o que ajuda e o que
 incomoda, em vez de supor.</p></div>
</div>
<h2>Palestras de inclusão</h2>
<p class="explica">Abertas e gratuitas. Os temas vêm das dúvidas que as mães mandam pelo WhatsApp (de forma anônima).</p>
<table><tr><th>Data</th><th>Tema</th><th>Formato</th><th>Situação</th></tr>{pal}</table>
<p><a class="btn zap" href="/whatsapp?p=mae">💬 Mandar uma dúvida pelo WhatsApp</a></p>"""
        return pagina("Acessibilidade e inclusão", corpo)

    # ---------------------------------------------------------------- admin
    def admin_entrada(self):
        corpo = """
<h1>Administração</h1><div class="card" style="max-width:560px">
<p>Painel da coordenadora geral.</p>
<p><a class="btn" href="/admin/entrar">Entrar como coordenadora (demonstração)</a></p>
<p class="explica"><b>Esqueceu o acesso?</b> Na versão real, a recuperação é feita em <b>duas etapas pelo número de telefone</b>:
(1) um código de uso único chega por SMS/WhatsApp no celular cadastrado da coordenadora e (2) a segunda administradora
confirma a troca. Nenhuma biometria é guardada. No protótipo não há senha nem credencial real.</p></div>"""
        return pagina("Administração", corpo)

    def admin(self):
        s = self.estado
        alertas = riscos.todos(s)
        oc = ind.ocupacao(s.voluntarias, s.plano_semanal)
        horas = ind.horas_por_pessoa(s.plano_semanal)
        vol_html = "".join(
            barra(v["nome"], horas.get(v["nome"], 0), max(dados.numero(v["horas_semana_disponiveis"]) or 0, 0.01),
                  f"{horas.get(v['nome'], 0):.0f} h de {dados.numero(v['horas_semana_disponiveis']) or 0:.0f} h",
                  "perigo" if horas.get(v["nome"], 0) > (dados.numero(v["horas_semana_disponiveis"]) or 0) else "")
            for v in ind.voluntarias_ativas(s.voluntarias))
        tarefas = "".join(
            f"<tr><td>{e(t['tarefa'])}</td><td>{e(t['responsavel']) or '<b style=color:#c8344a>sem responsável</b>'}</td>"
            f"<td>{t['dia'][8:]}/{t['dia'][5:7]}</td><td>{t['horas']} h</td><td>{e(t['meta_relacionada'])}</td><td>{e(t['status'])}</td></tr>"
            for t in s.plano_semanal)
        metas = "".join(
            f"<tr><td>{e(m['id'])}</td><td>{e(m['meta_smart'])}</td><td>{e(m['indicador'])}</td><td>{m['linha_base']} → {m['alvo']}</td>"
            f"<td>{e(m['responsavel'])}</td><td class='explica'>{e(m['origem'])}</td></tr>" for m in s.metas_smart)
        atas_zap = ""
        for reg in s.atas_whatsapp:
            itens = "".join(f"<li>{e(x['tarefa'])}: {e(x['responsavel'] or 'SEM RESPONSÁVEL')}"
                            f"{' até ' + x['prazo'].strftime('%d/%m') if x['prazo'] else ''}</li>"
                            for x in reg["ata"]["encaminhamentos"])
            atas_zap += f"<div class='card'><b>{e(reg['audio']['titulo'])}</b><ul>{itens}</ul></div>"
        atas_hist = "".join(
            f"<tr><td>{a['data']}</td><td>{e(a['pauta'])}</td><td>{e(a['decisoes'])}</td><td>{e(a['encaminhamentos'])}</td></tr>"
            for a in s.atas)
        duv = "".join(f"<li><span class='tag'>{e(d['tema'])}</span> {e(d['duvida'])}</li>" for d in s.duvidas)
        contatos = "".join(f"<li>{e(c['nome'])} ({'voluntária' if c['tipo'] == 'voluntaria' else 'doador'}): {e(c['contato'])}</li>"
                           for c in s.contatos) or "<li>Nenhum contato novo hoje.</li>"
        lanc = "".join(
            f"<tr><td>{l['data']}</td><td>{'Entrada' if l['tipo'] == 'entrada' else 'Saída'}</td><td>{e(l['projeto'])}</td>"
            f"<td>{e(l['descricao'])}</td><td>{fin.brl(l['valor'])}</td></tr>" for l in reversed(s.lancamentos[-8:]))
        altos = sum(1 for a in alertas if a.gravidade == "alta")
        corpo = f"""
<h1>Painel da coordenadora</h1>
<p class="explica">Hoje é {HOJE:%d/%m/%Y} (data do cenário). Acesso de demonstração · <a href="/admin/sair">sair</a></p>
<div class="grade">
 <div class="card"><div class="kpi">{altos}<small>alertas urgentes de {len(alertas)}</small></div></div>
 <div class="card"><div class="kpi">{oc['percentual']}%<small>da capacidade da equipe usada nesta semana ({oc['demanda']:.0f} h de {oc['capacidade']:.0f} h)</small></div></div>
 <div class="card"><div class="kpi">{len(s.duvidas)}<small>dúvidas das mães na pauta de {PROXIMA_REUNIAO:%d/%m}</small></div></div>
 <div class="card"><div class="kpi">{fin.brl(fin.totais(s.lancamentos)['saldo'])}<small>saldo do ano</small></div></div>
</div>
<h2>⚠️ Alertas e o que fazer</h2>{lista_alertas(alertas)}
<h2>📋 Pauta da próxima reunião ({PROXIMA_REUNIAO:%d/%m})</h2>
<div class="card"><b>Dúvidas das mães (anônimas)</b><ul>{duv}</ul><b>Contatos novos pelo site</b><ul>{contatos}</ul></div>
<h2>🎙️ Atas geradas por áudio no WhatsApp</h2>{atas_zap or "<p class='explica'>Nenhuma ainda. Mande um áudio na aba WhatsApp.</p>"}
<h2>👥 Semana da equipe (14 a 18/12)</h2>
<div class="card">{vol_html}</div>
<table style="margin-top:10px"><tr><th>Tarefa</th><th>Responsável</th><th>Dia</th><th>Horas</th><th>Meta</th><th>Status</th></tr>{tarefas}</table>
<h2>🎯 Metas SMART (rascunho para aprovação da ONG)</h2>
<table><tr><th>#</th><th>Meta</th><th>Indicador</th><th>Base → Alvo</th><th>Responsável</th><th>Veio de</th></tr>{metas}</table>
<h2>💰 Últimos lançamentos</h2>
<table><tr><th>Data</th><th>Tipo</th><th>Projeto</th><th>Descrição</th><th>Valor</th></tr>{lanc}</table>
<h2>🗂️ Atas registradas (ago–dez)</h2>
<table><tr><th>Data</th><th>Pauta</th><th>Decisão</th><th>Encaminhamentos</th></tr>{atas_hist}</table>"""
        return pagina("Administração", corpo)

    # -------------------------------------------------------------- whatsapp
    RAPIDAS = {
        "coordenadora": ["alertas", "resumo", "pauta", "gastei 350 em barraca pra feira", "recebi 300 de doação", "barracas: Gabriela"],
        "voluntaria": ["minhas tarefas", "não vou poder essa semana", "feito"],
        "mae": ["Meu filho fica muito agitado com barulho no mercado, o que eu faço?",
                "Como falo com a escola sobre a minha filha?"],
        "doador": ["relatório", "quero doar"],
    }

    def whatsapp(self, persona):
        persona = persona if persona in PERSONAS else "coordenadora"
        abas = "".join(f'<a class="{"on" if p == persona else ""}" href="/whatsapp?p={p}">{e(n)}</a>' for p, n in PERSONAS.items())
        msgs = "".join(f'<div class="msg {m["de"]}">{negrito_zap(e(m["texto"]))}<span class="h">{m["hora"]}</span></div>'
                       for m in self.zap.conversas[persona])
        rapidas = "".join(
            f'<form method="post" action="/whatsapp" style="display:inline"><input type="hidden" name="p" value="{persona}">'
            f'<input type="hidden" name="texto" value="{e(r)}"><button>{e(r)}</button></form>' for r in self.RAPIDAS[persona])
        if persona == "coordenadora":
            rapidas = "".join(
                f'<form method="post" action="/whatsapp" style="display:inline"><input type="hidden" name="p" value="coordenadora">'
                f'<input type="hidden" name="audio" value="{a["id"]}"><button>🎙️ {e(a["titulo"])}</button></form>'
                for a in self.estado.audios) + rapidas
        corpo = f"""
<h1 style="text-align:center">WhatsApp da Juntas (simulado)</h1>
<p class="explica" style="text-align:center">Demonstração: escolha quem está conversando. Na versão real, é o mesmo número de WhatsApp da ONG.</p>
<div class="abas">{abas}</div>
<div class="rapidas">{rapidas}</div>
<div class="zapwrap"><div class="zaptopo">💜 Juntas Somos Mais Fortes · {e(PERSONAS[persona])}</div>
<div class="zapmsgs" id="msgs">{msgs}</div>
<form class="zapform" method="post" action="/whatsapp"><input type="hidden" name="p" value="{persona}">
<input name="texto" placeholder="Mensagem" autocomplete="off" autofocus><button>Enviar</button></form></div>
<script>var m=document.getElementById('msgs');m.scrollTop=m.scrollHeight;</script>"""
        return pagina("WhatsApp", corpo)


class Handler(BaseHTTPRequestHandler):
    app = None

    def _enviar(self, corpo, status=200, extra=None):
        dados_b = corpo.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(dados_b)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(dados_b)

    def _redirecionar(self, para, extra=None):
        self.send_response(303)
        self.send_header("Location", para)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)
        a = self.app
        logado = "demo=coordenadora" in (self.headers.get("Cookie") or "")
        rotas = {
            "/": a.inicio, "/transparencia": a.transparencia, "/acessibilidade": a.acessibilidade,
            "/quero-ajudar": lambda: a.quero_ajudar(q.get("ok", [None])[0]),
            "/whatsapp": lambda: a.whatsapp(q.get("p", ["coordenadora"])[0]),
            "/admin": a.admin if logado else a.admin_entrada,
        }
        if url.path == "/admin/entrar":
            return self._redirecionar("/admin", {"Set-Cookie": "demo=coordenadora; Path=/; HttpOnly; SameSite=Lax"})
        if url.path == "/admin/sair":
            return self._redirecionar("/admin", {"Set-Cookie": "demo=; Path=/; Max-Age=0"})
        if url.path in rotas:
            return self._enviar(rotas[url.path]())
        self._enviar(pagina("Não encontrado", "<h1>Página não encontrada</h1><p><a href='/'>Voltar</a></p>"), 404)

    def do_POST(self):
        tamanho = min(int(self.headers.get("Content-Length", 0)), 10_000)
        campos = {k: v[0] for k, v in parse_qs(self.rfile.read(tamanho).decode("utf-8")).items()}
        url = urlparse(self.path)
        if url.path == "/whatsapp":
            p = campos.get("p", "coordenadora")
            if p in PERSONAS and (campos.get("texto", "").strip() or campos.get("audio")):
                self.app.zap.receber(p, campos.get("texto", "")[:500], campos.get("audio"))
            return self._redirecionar(f"/whatsapp?p={p}")
        if url.path == "/quero-ajudar":
            nome = campos.get("nome", "").strip()[:60]
            if nome and campos.get("contato", "").strip():
                self.app.registrar_contato(campos.get("tipo", ""), nome, campos["contato"].strip()[:30],
                                           campos.get("mensagem", "").strip()[:400])
                from urllib.parse import quote
                return self._redirecionar(f"/quero-ajudar?ok={quote(nome)}")
            return self._redirecionar("/quero-ajudar")
        self._enviar("Não encontrado", 404)

    def log_message(self, formato, *args):
        pass


def main(porta=8000):
    Handler.app = App()
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Handler)
    print(f"Juntas Somos Mais Fortes (protótipo) em http://localhost:{porta}  ·  Ctrl+C para sair")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    import sys
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
