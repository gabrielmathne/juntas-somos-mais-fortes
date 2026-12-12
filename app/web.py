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
.subabas{display:flex;flex-wrap:wrap;gap:4px;border-bottom:2px solid #ece3f3;margin:14px 0 22px}
.subabas a{padding:10px 16px;text-decoration:none;color:#5a5163;font-weight:600;border-bottom:3px solid transparent;margin-bottom:-2px}
.subabas a.on{color:#6b2fa3;border-color:#6b2fa3}
.cabeca{display:flex;flex-wrap:wrap;align-items:baseline;gap:14px}.cabeca h1{margin:0}
.rotulo{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:#7a6f84;font-weight:600}
.card .kpi{margin:4px 0 2px}.card small{color:#6d6377}
a.card.atalho{text-decoration:none;color:inherit;transition:transform .1s,box-shadow .1s}a.card.atalho:hover{transform:translateY(-2px);box-shadow:0 4px 12px #6b2fa322}
a.card.vermelho{border-top:4px solid #c8344a}a.card.vermelho .kpi{color:#c8344a}
.card.mini .kpi{font-size:1.4rem}
details.grupo{margin:10px 0}details summary{cursor:pointer;font-weight:700;padding:8px 0;font-size:1.05rem}
.ponto{display:inline-block;width:10px;height:10px;border-radius:50%;background:#8d4fc8}.ponto.alerta{background:#d9822b}.ponto.perigo{background:#c8344a}
.vermelho-txt{color:#c8344a}.verde-txt{color:#1d6b3a;font-weight:600}
h2{color:#3d2a52}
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


def lista_alertas(alertas, compacto=False):
    if not alertas:
        return "<p>Nenhum alerta. 🎉</p>"
    if compacto:
        return "".join(
            f'<div class="alerta-item {a.gravidade}"><b>{e(a.titulo)}</b><br>'
            f'<span class="sug">👉 {e(a.sugestao)}</span></div>' for a in alertas)
    return "".join(
        f'<div class="alerta-item {a.gravidade}"><b>{e(a.titulo)}</b> <span class="tag">{e(a.origem)}</span><br>'
        f'<span class="explica">{e(a.detalhe)}</span><br><span class="sug">👉 {e(a.sugestao)}</span></div>'
        for a in alertas)


def abas(base, atual, itens):
    return '<nav class="subabas">' + "".join(
        f'<a class="{"on" if chave == atual else ""}" href="{base}?aba={chave}">{e(nome)}</a>'
        for chave, nome in itens) + "</nav>"


def cor_orcamento(percentual):
    return "perigo" if percentual > 100 else "alerta" if percentual >= 90 else ""


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def nome_mes(aaaa_mm):
    return f"{MESES[int(aaaa_mm[5:7]) - 1]}/{aaaa_mm[2:4]}"


def cartao_meta(m):
    base, alvo = float(m["linha_base"]), float(m["alvo"])
    progresso = f"{m['linha_base']} → {m['alvo']}"
    return (f'<div class="card"><span class="rotulo">{e(m["objetivo"])}</span>'
            f'<p style="margin:.4em 0">{e(m["meta_smart"])}</p>'
            f'{barra("Hoje → meta", base, alvo, progresso)}'
            f'<small class="explica">{e(m["indicador"])} · responsável: {e(m["responsavel"])} · até {m["prazo"][5:7]}/{m["prazo"][:4]}</small></div>')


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
    def transparencia(self, aba="resumo"):
        s = self.estado
        tot = fin.totais(s.lancamentos)
        itens = [("resumo", "Resumo"), ("projetos", "Projetos"), ("metas", "Metas 2027"), ("atendimentos", "Atendimentos")]
        aba = aba if aba in dict(itens) else "resumo"
        topo = f"""
<h1>Transparência</h1>
<p class="explica">Para onde vai cada real. Aberto a todos, sem login. Só números somados, nunca nomes (LGPD).
<b>Valores sintéticos de 2026.</b></p>
{abas('/transparencia', aba, itens)}"""

        if aba == "resumo":
            cem = fin.cada_100_reais(s.lancamentos)
            cpp = fin.custo_por_pessoa(s.lancamentos, s.atendimentos, s.palestras)
            cards_cpp = "".join(
                f'<div class="card mini"><span class="rotulo">{e(p)}</span><div class="kpi">{fin.brl(c["por_pessoa"])}</div>'
                f'<small class="explica">por pessoa · {c["pessoas"]:.0f} atendidas</small></div>'
                for p, c in cpp.items() if c["por_pessoa"])
            corpo = f"""{topo}
<div class="grade">
 <div class="card"><span class="rotulo">Recebemos</span><div class="kpi">{fin.brl(tot['entradas'])}</div></div>
 <div class="card"><span class="rotulo">Aplicamos</span><div class="kpi">{fin.brl(tot['saidas'])}</div></div>
 <div class="card"><span class="rotulo">Em caixa</span><div class="kpi">{fin.brl(tot['saldo'])}</div></div>
</div>
<h2>De cada R$ 100 gastos</h2>
<div class="card">{''.join(barra(p, v, 100, f'R$ {v:.0f}') for p, v in cem.items())}</div>
<h2>Quanto custa atender cada pessoa</h2>
<div class="grade">{cards_cpp}</div>
<p class="explica">Gasto do projeto no ano ÷ pessoas atendidas registradas.</p>"""

        elif aba == "projetos":
            orc = fin.situacao_orcamento(s.lancamentos, s.orcamento)
            ent = fin.entradas_por_origem(s.lancamentos)
            cat = fin.gasto_por_categoria(s.lancamentos)
            corpo = f"""{topo}
<h2>Orçamento de cada projeto</h2>
<div class="card">{''.join(barra(p, o['gasto'], o['orcado'], f"{o['percentual']:.0f}% usado", cor_orcamento(o['percentual'])) for p, o in orc.items())}
<p class="explica legenda"><span class="ponto"></span> dentro do previsto &nbsp; <span class="ponto alerta"></span> acima de 90% &nbsp; <span class="ponto perigo"></span> passou do previsto</p></div>
<div class="grade" style="margin-top:16px">
 <div class="card"><h3>De onde vem o dinheiro</h3>{''.join(barra(o.capitalize(), v, tot['entradas'], fin.brl(v)) for o, v in ent.items())}</div>
 <div class="card"><h3>Com o que gastamos</h3>{''.join(barra(c.capitalize(), v, tot['saidas'], fin.brl(v)) for c, v in cat.items())}</div>
</div>"""

        elif aba == "metas":
            corpo = f"""{topo}
<p class="explica">Rascunho das metas para 2027, para aprovação da ONG.</p>
<div class="grade">{''.join(cartao_meta(m) for m in s.metas_smart)}</div>"""

        else:
            atend = ind.atendimentos_mensais(s.atendimentos)
            mensal = fin.mensal(s.lancamentos)
            max_a = max(atend.values())
            max_m = max(max(v["entrada"], v["saida"]) for v in mensal.values())
            linhas_fin = "".join(
                f"<tr><td>{nome_mes(m)}</td><td>{fin.brl(v['entrada'])}</td><td>{fin.brl(v['saida'])}</td>"
                f"<td style='width:35%'>{barra('', v['saida'], max_m, '')}</td></tr>" for m, v in mensal.items())
            corpo = f"""{topo}
<h2>Pessoas atendidas por mês</h2>
<div class="card">{''.join(barra(nome_mes(m), v, max_a, f'{v:.0f}') for m, v in atend.items())}
<p class="explica">Abril sem registro da roda de conversa. Dezembro inclui a estimativa da feira.</p></div>
<details class="card" style="margin-top:16px"><summary>Ver entradas e saídas mês a mês</summary>
<table><tr><th>Mês</th><th>Entrou</th><th>Saiu</th><th></th></tr>{linhas_fin}</table></details>"""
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

    def admin(self, aba="hoje"):
        s = self.estado
        alertas = riscos.todos(s)
        urgentes = [a for a in alertas if a.gravidade == "alta"]
        oc = ind.ocupacao(s.voluntarias, s.plano_semanal)
        tot = fin.totais(s.lancamentos)
        itens = [("hoje", "Hoje"), ("alertas", f"Alertas ({len(alertas)})"), ("equipe", "Equipe"),
                 ("dinheiro", "Dinheiro"), ("metas", "Metas"), ("reunioes", "Reuniões")]
        aba = aba if aba in dict(itens) else "hoje"
        topo = f"""
<div class="cabeca"><h1>Olá, Célia 💜</h1>
<span class="explica">{HOJE:%d/%m/%Y} · acesso de demonstração · <a href="/admin/sair">sair</a></span></div>
{abas('/admin', aba, itens)}"""

        if aba == "hoje":
            novos = len(s.contatos)
            corpo = f"""{topo}
<div class="grade">
 <a class="card atalho {'vermelho' if urgentes else ''}" href="/admin?aba=alertas"><span class="rotulo">Precisa de você</span>
  <div class="kpi">{len(urgentes)}</div><small>alertas urgentes</small></a>
 <a class="card atalho" href="/admin?aba=equipe"><span class="rotulo">Equipe na semana</span>
  <div class="kpi">{oc['percentual']:.0f}%</div><small>{oc['demanda']:.0f} h de {oc['capacidade']:.0f} h ocupadas</small></a>
 <a class="card atalho" href="/admin?aba=dinheiro"><span class="rotulo">Em caixa</span>
  <div class="kpi">{fin.brl(tot['saldo'])}</div><small>saldo de 2026</small></a>
 <a class="card atalho" href="/admin?aba=reunioes"><span class="rotulo">Reunião de {PROXIMA_REUNIAO:%d/%m}</span>
  <div class="kpi">{len(s.duvidas)}</div><small>dúvidas das mães{f' · {novos} contato(s) novo(s)' if novos else ''}</small></a>
</div>
<h2>Faça primeiro</h2>
{lista_alertas(urgentes[:3], compacto=True)}
<p><a href="/admin?aba=alertas">Ver todos os {len(alertas)} alertas →</a></p>"""

        elif aba == "alertas":
            grupos = [("alta", "🔴 Urgente"), ("media", "🟡 Atenção"), ("baixa", "🔵 Para acompanhar")]
            blocos = ""
            for g, nome in grupos:
                lista = [a for a in alertas if a.gravidade == g]
                if not lista:
                    continue
                aberto = " open" if g == "alta" else ""
                blocos += (f'<details class="grupo"{aberto}><summary>{nome} <span class="tag">{len(lista)}</span></summary>'
                           f'{lista_alertas(lista)}</details>')
            corpo = f"""{topo}<p class="explica">Cada alerta traz uma sugestão do que fazer.</p>{blocos}"""

        elif aba == "equipe":
            horas = ind.horas_por_pessoa(s.plano_semanal)
            com_tarefa = [v for v in ind.voluntarias_ativas(s.voluntarias) if v["nome"] in horas]
            sem_tarefa = [v["nome"].split()[0] for v in ind.voluntarias_ativas(s.voluntarias) if v["nome"] not in horas]
            barras = "".join(
                barra(v["nome"], horas[v["nome"]], max(dados.numero(v["horas_semana_disponiveis"]) or 0, 0.01),
                      f"{horas[v['nome']]:.0f} de {dados.numero(v['horas_semana_disponiveis']) or 0:.0f} h",
                      "perigo" if horas[v["nome"]] > (dados.numero(v["horas_semana_disponiveis"]) or 0) else "")
                for v in com_tarefa)
            tarefas = "".join(
                f"<tr><td>{t['dia'][8:]}/{t['dia'][5:7]}</td><td>{e(t['tarefa'])}</td>"
                f"<td>{e(t['responsavel'].split()[0]) if t['responsavel'] else '<b class=vermelho-txt>sem responsável</b>'}</td>"
                f"<td>{t['horas']} h</td></tr>" for t in sorted(s.plano_semanal, key=lambda t: t['dia']))
            corpo = f"""{topo}
<div class="card">{barra('Equipe toda', oc['demanda'], oc['capacidade'], f"{oc['demanda']:.0f} de {oc['capacidade']:.0f} h ({oc['percentual']:.0f}%)")}</div>
<h2>Quem está com tarefa (14 a 18/12)</h2><div class="card">{barras}
<p class="explica">Livres esta semana: {', '.join(sem_tarefa)}.</p></div>
<h2>Tarefas da semana</h2>
<table><tr><th>Dia</th><th>Tarefa</th><th>Quem</th><th>Horas</th></tr>{tarefas}</table>"""

        elif aba == "dinheiro":
            orc = fin.situacao_orcamento(s.lancamentos, s.orcamento)
            lanc = "".join(
                f"<tr><td>{l['data'][8:]}/{l['data'][5:7]}</td><td>{e(l['projeto'])}</td>"
                f"<td>{e(l['descricao'].replace('Via WhatsApp: ', '💬 '))}</td>"
                f"<td class='{'verde-txt' if l['tipo'] == 'entrada' else ''}'>{'+' if l['tipo'] == 'entrada' else '−'} {fin.brl(l['valor'])}</td></tr>"
                for l in reversed(s.lancamentos[-6:]))
            corpo = f"""{topo}
<div class="grade">
 <div class="card"><span class="rotulo">Entrou</span><div class="kpi">{fin.brl(tot['entradas'])}</div></div>
 <div class="card"><span class="rotulo">Saiu</span><div class="kpi">{fin.brl(tot['saidas'])}</div></div>
 <div class="card"><span class="rotulo">Em caixa</span><div class="kpi">{fin.brl(tot['saldo'])}</div></div>
</div>
<h2>Orçamento por projeto</h2>
<div class="card">{''.join(barra(p, o['gasto'], o['orcado'], f"{fin.brl(o['gasto'])} de {fin.brl(o['orcado'])}", cor_orcamento(o['percentual'])) for p, o in orc.items())}</div>
<h2>Últimos lançamentos</h2>
<table><tr><th>Data</th><th>Projeto</th><th>Descrição</th><th>Valor</th></tr>{lanc}</table>
<p class="explica">Para lançar, mande no WhatsApp: "gastei 50 em lanche da roda".</p>"""

        elif aba == "metas":
            corpo = f"""{topo}<p class="explica">Rascunho para aprovação da ONG. A IA sugere, a ONG decide.</p>
<div class="grade">{''.join(cartao_meta(m) for m in s.metas_smart)}</div>"""

        else:
            duv = "".join(f"<li><span class='tag'>{e(d['tema'])}</span> {e(d['duvida'])}</li>" for d in s.duvidas)
            contatos = "".join(f"<li>{e(c['nome'])} · {'quer ser voluntária' if c['tipo'] == 'voluntaria' else 'quer doar'} · {e(c['contato'])}</li>"
                               for c in s.contatos)
            soltos = [a.titulo.split(': ', 1)[-1] for a in alertas if "responsável" in a.titulo.lower()]
            atas_zap = ""
            for reg in s.atas_whatsapp:
                itens_ata = "".join(f"<li>{e(x['tarefa'])}: <b>{e(x['responsavel'] or 'sem responsável')}</b>"
                                    f"{' até ' + x['prazo'].strftime('%d/%m') if x['prazo'] else ''}</li>"
                                    for x in reg["ata"]["encaminhamentos"])
                atas_zap += f"<div class='card'><b>🎙️ {e(reg['audio']['titulo'])}</b><ul>{itens_ata}</ul></div>"
            hist = "".join(
                f"<tr><td>{a['data'][8:]}/{a['data'][5:7]}</td><td>{e(a['pauta'])}</td><td>{e(a['decisoes'])}</td><td>{e(a['encaminhamentos'])}</td></tr>"
                for a in s.atas)
            corpo = f"""{topo}
<h2>Pauta de {PROXIMA_REUNIAO:%d/%m}</h2>
<div class="grade">
 <div class="card"><h3>Dúvidas das mães</h3><ul>{duv}</ul></div>
 <div class="card"><h3>Precisa de responsável</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in soltos) or '<li>Nada pendente.</li>'}</ul>
 {f'<h3>Contatos novos pelo site</h3><ul>{contatos}</ul>' if contatos else ''}</div>
</div>
<h2>Atas feitas por áudio</h2>
{atas_zap or "<p class='explica'>Nenhuma ainda. Mande um áudio da reunião no WhatsApp.</p>"}
<details class="card" style="margin-top:16px"><summary>Ver atas anteriores (ago a dez)</summary>
<table><tr><th>Data</th><th>Pauta</th><th>Decisão</th><th>Encaminhamentos</th></tr>{hist}</table></details>"""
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
            "/": a.inicio, "/acessibilidade": a.acessibilidade,
            "/transparencia": lambda: a.transparencia(q.get("aba", ["resumo"])[0]),
            "/quero-ajudar": lambda: a.quero_ajudar(q.get("ok", [None])[0]),
            "/whatsapp": lambda: a.whatsapp(q.get("p", ["coordenadora"])[0]),
            "/admin": (lambda: a.admin(q.get("aba", ["hoje"])[0])) if logado else a.admin_entrada,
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
