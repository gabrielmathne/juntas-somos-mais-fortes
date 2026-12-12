"""Site da Juntas Somos Mais Fortes (protótipo, dados sintéticos).

Servidor só com a biblioteca padrão do Python: nenhuma dependência, nenhum custo.
Rodar:  python -m app.web   e abrir http://localhost:8000
"""
import html
from pathlib import Path
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .nucleo import dados, financeiro as fin, indicadores as ind, riscos
from .nucleo.dados import HOJE, PROXIMA_REUNIAO
from .nucleo.whatsapp import PERSONAS, WhatsAppSimulado

e = html.escape

CSS = """
:root{--roxo:#5b2a91;--roxo2:#7c4dbb;--lilas:#f1eaf8;--lilas2:#e4d6f2;--texto:#231b2e;--suave:#6b6276;--fundo:#f7f5fa;
--verde:#14804a;--laranja:#c96d12;--vermelho:#c0303f;--azul:#2f6fca;--raio:16px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:"Segoe UI",system-ui,-apple-system,Roboto,sans-serif;color:var(--texto);background:var(--fundo);line-height:1.55;font-size:16px}
a{color:var(--roxo)}
.topo{background:#fff;border-bottom:1px solid #ece6f3;position:sticky;top:0;z-index:5}
.topo .in{max-width:1120px;margin:0 auto;padding:10px 20px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 18px}
.marca{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--texto);margin-right:auto}
.marca .logo{height:46px;width:auto;display:block}
.ajuda{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:22px;align-items:start}
@media(max-width:820px){.ajuda{grid-template-columns:1fr}}
.formas{list-style:none;padding:0;margin:8px 0 0}.formas li{padding:10px 0;border-bottom:1px solid var(--lilas2)}.formas li:last-child{border:0}
.formas b{display:block}.formas span{color:var(--suave);font-size:.9rem}
.logo-hero{max-width:280px;width:100%;background:#fff;border-radius:16px;padding:10px 14px;margin-bottom:14px}
.marca b{font-size:1.05rem;line-height:1.1}.marca small{display:block;color:var(--suave);font-weight:400;font-size:.78rem}
.topo nav{display:flex;flex-wrap:wrap;gap:4px}
.topo nav a{padding:8px 12px;border-radius:999px;text-decoration:none;color:var(--suave);font-weight:600;font-size:.93rem}
.topo nav a:hover{background:var(--lilas);color:var(--roxo)}.topo nav a.on{background:var(--lilas);color:var(--roxo)}
.topo nav a.zapnav{background:#e7f6ec;color:var(--verde)}
.faixa{background:#fff8e1;color:#6a5100;text-align:center;font-size:.8rem;padding:5px 10px;border-bottom:1px solid #f3e6b5}
main{max-width:1120px;margin:0 auto;padding:28px 20px 70px}
h1{font-size:2rem;line-height:1.2;margin:.1em 0 .3em;letter-spacing:-.01em}h2{font-size:1.25rem;margin:2em 0 .7em;color:#33234a}h3{margin:.2em 0 .6em;font-size:1.02rem}
.explica{color:var(--suave);font-size:.95rem;margin-top:0}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.grade.dois{grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.card{background:#fff;border-radius:var(--raio);padding:18px 20px;border:1px solid #ece6f3}
.kpi{font-size:1.75rem;font-weight:700;color:var(--roxo);line-height:1.15}
.rotulo{display:block;font-size:.74rem;text-transform:uppercase;letter-spacing:.06em;color:var(--suave);font-weight:700;margin-bottom:4px}
.card small{color:var(--suave)}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--roxo);color:#fff;border:0;border-radius:999px;padding:13px 24px;font-size:1rem;font-weight:700;text-decoration:none;cursor:pointer}
.btn:hover{filter:brightness(1.08)}.btn.zap{background:#1c9d55}.btn.claro{background:#fff;color:var(--roxo);border:2px solid var(--lilas2)}
.hero{background:linear-gradient(135deg,#5b2a91 0%,#8a55c9 100%);color:#fff;border-radius:24px;padding:42px 36px;display:grid;grid-template-columns:1.4fr 1fr;gap:28px;align-items:center}
.hero h1{color:#fff;font-size:2.3rem}.hero p{color:#efe6fa;font-size:1.08rem;max-width:560px}.hero .btn.claro{border-color:#fff}
.hero .caixa{background:#ffffff1f;border:1px solid #ffffff38;border-radius:18px;padding:18px 20px}
.hero .caixa div{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid #ffffff26}.hero .caixa div:last-child{border:0}
.hero .caixa b{font-size:1.25rem}
@media(max-width:820px){.hero{grid-template-columns:1fr;padding:28px 22px}.hero h1{font-size:1.8rem}}
.passos{counter-reset:p}.passo{display:flex;gap:14px;align-items:flex-start}
.passo .n{flex:none;width:34px;height:34px;border-radius:50%;background:var(--lilas);color:var(--roxo);font-weight:800;display:grid;place-items:center}
.barra{margin:10px 0}.barra .rot{display:flex;justify-content:space-between;gap:10px;font-size:.92rem;margin-bottom:3px}
.barra .trilho{background:var(--lilas);border-radius:8px;height:12px;overflow:hidden}.barra .cheio{background:var(--roxo2);height:100%;border-radius:8px}
.barra .cheio.alerta{background:var(--laranja)}.barra .cheio.perigo{background:var(--vermelho)}
.alerta-item{border-left:5px solid #ccc;background:#fff;border-radius:12px;padding:12px 16px;margin:10px 0;border-top:1px solid #f0ebf5;border-right:1px solid #f0ebf5;border-bottom:1px solid #f0ebf5}
.alerta-item.alta{border-left-color:var(--vermelho)}.alerta-item.media{border-left-color:var(--laranja)}.alerta-item.baixa{border-left-color:var(--azul)}
.alerta-item .sug{color:var(--verde);font-weight:600;font-size:.93rem}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;border:1px solid #ece6f3}
td,th{padding:10px 12px;border-bottom:1px solid #f2edf6;text-align:left;font-size:.92rem;vertical-align:top}th{background:#faf7fd;color:var(--suave);font-size:.78rem;text-transform:uppercase;letter-spacing:.04em}
.tag{display:inline-block;background:var(--lilas);color:var(--roxo);border-radius:999px;padding:1px 10px;font-size:.78rem;font-weight:600}
.tag.verde{background:#e3f4ea;color:var(--verde)}.tag.laranja{background:#fdf0e1;color:var(--laranja)}
form.campos label{display:block;margin:12px 0 4px;font-weight:600}
form.campos input,form.campos select,form.campos textarea{width:100%;padding:12px;border:1px solid var(--lilas2);border-radius:12px;font-size:1rem;font-family:inherit}
.subabas{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 24px}
.subabas a{padding:9px 16px;text-decoration:none;color:var(--suave);font-weight:600;border-radius:999px;background:#fff;border:1px solid #ece6f3;font-size:.93rem}
.subabas a.on{color:#fff;background:var(--roxo);border-color:var(--roxo)}
.cabeca{display:flex;flex-wrap:wrap;align-items:baseline;gap:14px}.cabeca h1{margin:0}
a.card.atalho{text-decoration:none;color:inherit;transition:transform .12s,box-shadow .12s}a.card.atalho:hover{transform:translateY(-2px);box-shadow:0 8px 20px #5b2a9118}
a.card.vermelho{border-top:4px solid var(--vermelho)}a.card.vermelho .kpi{color:var(--vermelho)}
.card.mini .kpi{font-size:1.4rem}
details.grupo{margin:10px 0}details summary{cursor:pointer;font-weight:700;padding:8px 0;font-size:1.02rem}
.ponto{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--roxo2)}.ponto.alerta{background:var(--laranja)}.ponto.perigo{background:var(--vermelho)}
.vermelho-txt{color:var(--vermelho)}.verde-txt{color:var(--verde);font-weight:600}
.matriz-topo{display:grid;grid-template-columns:1fr 1fr;gap:16px}@media(max-width:760px){.matriz-topo{grid-template-columns:1fr}}
.matriz-topo .card{background:linear-gradient(135deg,#fff,#f6f0fc)}.matriz-topo p{font-size:1.08rem;margin:.2em 0 0}
.objetivo{border-left:5px solid var(--roxo2)}.objetivo .num{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--roxo);color:#fff;font-weight:800;font-size:.9rem;margin-right:8px}
.fluxo{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px}@media(max-width:900px){.fluxo{grid-template-columns:1fr}}
.fluxo>div{background:#faf7fd;border-radius:12px;padding:12px 14px}.fluxo ul{margin:.3em 0 0;padding-left:1.1em;font-size:.9rem}
/* WhatsApp simulado */
.zapapp{display:grid;grid-template-columns:300px 1fr;max-width:980px;margin:0 auto;background:#fff;border-radius:20px;overflow:hidden;border:1px solid #e3dceb;box-shadow:0 10px 30px #2b1d4014;min-height:600px}
@media(max-width:820px){.zapapp{grid-template-columns:1fr}.zaplista{display:flex;overflow-x:auto}.zaplista a{min-width:200px}}
.zaplista{background:#fff;border-right:1px solid #eee}.zaplista .titulo{background:#075e54;color:#fff;padding:16px;font-weight:700}
.zaplista a{display:flex;gap:10px;padding:12px 14px;border-bottom:1px solid #f1f1f1;text-decoration:none;color:var(--texto)}
.zaplista a.on{background:#f0f2f5}.zaplista .av{flex:none;width:42px;height:42px;border-radius:50%;display:grid;place-items:center;font-size:20px;background:#e9e1f3}
.zaplista .nm{font-weight:700;font-size:.93rem}.zaplista .ult{font-size:.8rem;color:#777;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:190px}
.zapchat{display:flex;flex-direction:column;background:#efeae2}
.zaptopo{background:#075e54;color:#fff;padding:12px 16px;font-weight:700;display:flex;align-items:center;gap:10px}
.zaptopo small{display:block;font-weight:400;opacity:.85;font-size:.78rem}
.zapmsgs{padding:16px;flex:1;min-height:340px;max-height:58vh;overflow-y:auto}
.msg{max-width:82%;padding:8px 11px;border-radius:10px;margin:6px 0;white-space:pre-wrap;font-size:.93rem;box-shadow:0 1px 1px #0000001a}
.msg.bot{background:#fff;border-top-left-radius:2px}.msg.pessoa{background:#d9fdd3;margin-left:auto;border-top-right-radius:2px}
.msg .h{display:block;text-align:right;font-size:.68rem;color:#8a8a8a}
.sugestoes{padding:8px 12px;background:#f7f7f7;border-top:1px solid #e7e7e7}
.sugestoes .rotulo{margin:0 0 6px}.sugestoes form{display:inline}
.sugestoes button{background:#fff;border:1px solid #cfc2de;color:#3d2a52;border-radius:999px;padding:6px 12px;margin:3px 2px;cursor:pointer;font-size:.84rem;font-family:inherit}
.sugestoes button:hover{background:var(--lilas)}.sugestoes button.audio{border-color:#9ad3b0;background:#effaf3}
.zapform{display:flex;gap:8px;padding:10px;background:#f0f2f5}
.zapform input{flex:1;padding:12px 16px;border-radius:999px;border:0;font-size:1rem;font-family:inherit}
.zapform button{background:#075e54;color:#fff;border:0;border-radius:999px;padding:0 18px;font-weight:700;cursor:pointer}
footer{text-align:center;color:var(--suave);font-size:.82rem;padding:24px}
"""

FORMAS_DE_AJUDAR = {
    "oficinas": ("Ensinar ou ajudar nas oficinas", "costura, culinária, artesanato, informática"),
    "palestra": ("Dar uma palestra ou orientação", "saúde, direitos, inclusão, finanças da casa"),
    "divulgacao": ("Divulgar a Juntas", "redes sociais, fotos, cartazes, contar para conhecidos"),
    "materiais": ("Doar materiais ou alimentos", "tecidos, linhas, lanche das rodas, itens para a feira"),
    "espaco": ("Emprestar espaço, transporte ou equipamento", "sala para oficina, carro no dia da feira"),
    "profissional": ("Ajudar com o que você faz no trabalho", "contabilidade, jurídico, design, psicologia"),
    "dinheiro": ("Fazer uma doação em dinheiro", "única ou mensal; tudo aparece na página de transparência"),
}
TEMPO = ["Ainda não sei", "Algumas horas por mês", "Uma vez por semana", "Só em eventos, como a feira"]

MENU = [("/", "Início"), ("/transparencia", "Transparência"), ("/quero-ajudar", "Quero ajudar"),
        ("/acessibilidade", "Inclusão"), ("/admin", "Gestão"), ("/whatsapp", "WhatsApp")]


def pagina(titulo, corpo, ativo=""):
    menu = "".join(
        f'<a class="{"on" if h == ativo else ""}{" zapnav" if h == "/whatsapp" else ""}" href="{h}">{t}</a>'
        for h, t in MENU)
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titulo)} · Juntas Somos Mais Fortes</title>
<style>{CSS}</style></head><body>
<div class="topo"><div class="in"><a class="marca" href="/"><img class="logo" src="/static/logo.png" alt="Logo Juntas Somos Mais Fortes"><b>Juntas Somos Mais Fortes<small>Recife · PE</small></b></a>
<nav>{menu}</nav></div></div>
<div class="faixa">Protótipo de hackathon · <b>todos os dados são sintéticos (fictícios)</b> · código gerado com IA (Claude Code)</div>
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
        return "<p>Nenhum alerta.</p>"
    if compacto:
        return "".join(
            f'<div class="alerta-item {a.gravidade}"><b>{e(a.titulo)}</b><br>'
            f'<span class="sug">O que fazer: {e(a.sugestao)}</span></div>' for a in alertas)
    return "".join(
        f'<div class="alerta-item {a.gravidade}"><b>{e(a.titulo)}</b> <span class="tag">{e(a.origem)}</span><br>'
        f'<span class="explica">{e(a.detalhe)}</span><br><span class="sug">O que fazer: {e(a.sugestao)}</span></div>'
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
<section class="hero"><div>
<img class="logo-hero" src="/static/logo.png" alt="Logo Juntas Somos Mais Fortes">
<h1>Juntas, nenhuma mãe fica sozinha.</h1>
<p>Apoiamos mulheres e mães de Recife, muitas chefes de família e mães de crianças neurodivergentes, com oficinas
de geração de renda, rodas de conversa, palestras de inclusão e a feira solidária.</p>
<p style="display:flex;flex-wrap:wrap;gap:10px;margin-top:22px"><a class="btn zap" href="/whatsapp">Falar no WhatsApp</a>
<a class="btn claro" href="/quero-ajudar">Quero ajudar</a></p></div>
<div class="caixa"><span class="rotulo" style="color:#e9dcf8">Em 2026 (dados sintéticos)</span>
<div><span>Atendimentos por mês</span><b>~{base:.0f}</b></div>
<div><span>Aplicado nos projetos</span><b>{fin.brl(tot['saidas'])}</b></div>
<div><span>Voluntárias ativas</span><b>{len(ind.voluntarias_ativas(self.estado.voluntarias))}</b></div>
<div><span>Palestras de inclusão</span><b>{sum(1 for p in self.estado.palestras if p['status'] == 'realizada')}</b></div>
</div></section>

<h2>Como funciona</h2>
<div class="grade">
 <div class="card passo"><span class="n">1</span><div><b>Tudo pelo WhatsApp</b><p class="explica">Sem aplicativo e sem senha. Mães, voluntárias e doadores falam com a ONG pelo número que já conhecem.</p></div></div>
 <div class="card passo"><span class="n">2</span><div><b>A gestão se organiza sozinha</b><p class="explica">O áudio da reunião vira tarefas com responsável e prazo, e o sistema avisa o que está em risco.</p></div></div>
 <div class="card passo"><span class="n">3</span><div><b>Transparência aberta</b><p class="explica">Qualquer pessoa vê para onde vai cada real e quanto custa atender cada mãe.</p></div></div>
</div>

<h2>O que fazemos</h2>
<div class="grade">
 <div class="card"><span class="rotulo">Toda terça, 14h</span><b>Oficina de costura</b><p class="explica">Aprender um ofício para gerar renda.</p></div>
 <div class="card"><span class="rotulo">Última sexta do mês</span><b>Roda de conversa</b><p class="explica">Acolhimento entre mães.</p></div>
 <div class="card"><span class="rotulo">Trimestral</span><b>Feira solidária</b><p class="explica">Venda do que é produzido nas oficinas.</p></div>
 <div class="card"><span class="rotulo">Aberta a todos</span><b>Palestras de inclusão</b><p class="explica"><a href="/acessibilidade">Como acolher pessoas no espectro autista →</a></p></div>
</div>"""
        return pagina("Início", corpo, "/")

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
        return pagina("Transparência", corpo, "/transparencia")

    # ---------------------------------------------------------- quero ajudar
    def quero_ajudar(self, enviado=None):
        aviso = ""
        if enviado:
            aviso = (f'<div class="alerta-item baixa"><b>Obrigada, {e(enviado)}!</b> A coordenação já recebeu um aviso '
                     'no WhatsApp e vai falar com você.</div>')
        opcoes = "".join(f'<option value="{k}">{e(t)}</option>' for k, (t, _) in FORMAS_DE_AJUDAR.items())
        tempos = "".join(f"<option>{e(t)}</option>" for t in TEMPO)
        formas = "".join(f"<li><b>{e(t)}</b><span>{e(x)}</span></li>" for t, x in FORMAS_DE_AJUDAR.values())
        corpo = f"""
<h1>Quero ajudar</h1>{aviso}
<p class="explica">Deixe só um jeito de falar com você. A coordenação recebe um aviso na hora pelo WhatsApp.
<b>Protótipo: use dados fictícios.</b></p>
<div class="ajuda">
<form class="campos card" method="post" action="/quero-ajudar">
<label for="tipo">1. Como você gostaria de ajudar?</label>
<select id="tipo" name="tipo">{opcoes}</select>
<label for="tempo">2. Quanto tempo você teria? (opcional)</label>
<select id="tempo" name="tempo">{tempos}</select>
<label for="nome">3. Seu nome (ou apelido)</label><input id="nome" name="nome" required maxlength="60">
<label for="contato">4. WhatsApp para a coordenação falar com você (fictício)</label><input id="contato" name="contato" required maxlength="30" placeholder="(81) 90000-0000">
<label for="mensagem">5. Quer contar mais alguma coisa? (opcional)</label>
<textarea id="mensagem" name="mensagem" rows="3" maxlength="400" placeholder="Ex.: sei costurar, posso aos sábados de manhã"></textarea>
<p><button class="btn" type="submit">Quero ajudar</button></p></form>
<aside class="card"><h2 style="margin-top:0">Dá para ajudar de muitos jeitos</h2>
<p class="explica">Ajudar não é só doar dinheiro. Um pouco do seu tempo, do que você sabe fazer ou de algo que você tem
em casa já muda a semana de muitas mães.</p>
<ul class="formas">{formas}</ul>
<p class="explica" style="margin-bottom:0">Não precisa ter experiência. A coordenação conversa com você e encontra o jeito
que cabe na sua rotina.</p></aside></div>"""
        return pagina("Quero ajudar", corpo, "/quero-ajudar")

    def registrar_contato(self, tipo, nome, contato, mensagem, tempo=""):
        tipo = {"voluntaria": "oficinas", "doador": "dinheiro"}.get(tipo, tipo)
        if tipo not in FORMAS_DE_AJUDAR:
            tipo = "oficinas"
        tempo = tempo if tempo in TEMPO else ""
        self.estado.contatos.append({"tipo": tipo, "nome": nome, "contato": contato, "mensagem": mensagem,
                                     "tempo": tempo, "data": HOJE.isoformat()})
        forma = FORMAS_DE_AJUDAR[tipo][0].lower()
        extra = (f" Tempo: {tempo.lower()}." if tempo and tempo != TEMPO[0] else "") + (f" Disse: \"{mensagem}\"." if mensagem else "")
        self.zap.notificar_coordenadora(f"Novo contato pelo site: {nome} quer {forma}.{extra} Responda em até 48 h.")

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
 <div class="card"><b>Fale com respeito</b><p class="explica">Use "pessoa no espectro autista", "criança neurodivergente"
 ou "criança com TEA". Nunca use apelidos ou termos que diminuem. Fale <i>com</i> a pessoa, não <i>sobre</i> ela na frente dela.</p></div>
 <div class="card"><b>Ambientes mais tranquilos</b><p class="explica">Barulho, luz forte e muita gente podem sobrecarregar.
 Ofereça um canto calmo, diminua o som e dê tempo. Agitação não é "birra" nem "má educação".</p></div>
 <div class="card"><b>Previsibilidade ajuda</b><p class="explica">Avise antes das mudanças de rotina. Explique o que vai
 acontecer com frases curtas e, se possível, com imagens.</p></div>
 <div class="card"><b>Apoie a mãe também</b><p class="explica">Ofereça ajuda concreta: ficar com outros filhos, acompanhar
 numa consulta, ouvir sem julgar. Quem cuida também precisa de cuidado.</p></div>
 <div class="card"><b>Na escola</b><p class="explica">A inclusão é um direito. A família pode conversar com a escola sobre
 adaptações. Leve suas dúvidas para a nossa palestra sobre escola e inclusão.</p></div>
 <div class="card"><b>Na dúvida, pergunte</b><p class="explica">Cada pessoa é única. Pergunte à família o que ajuda e o que
 incomoda, em vez de supor.</p></div>
</div>
<h2>Palestras de inclusão</h2>
<p class="explica">Abertas e gratuitas. Os temas vêm das dúvidas que as mães mandam pelo WhatsApp (de forma anônima).</p>
<table><tr><th>Data</th><th>Tema</th><th>Formato</th><th>Situação</th></tr>{pal}</table>
<p><a class="btn zap" href="/whatsapp?p=mae">Mandar uma dúvida pelo WhatsApp</a></p>"""
        return pagina("Acessibilidade e inclusão", corpo, "/acessibilidade")

    # ---------------------------------------------------------------- admin
    def admin_entrada(self):
        corpo = """
<h1>Administração</h1><div class="card" style="max-width:560px">
<p>Painel da coordenadora geral.</p>
<p><a class="btn" href="/admin/entrar">Entrar como coordenadora (demonstração)</a></p>
<p class="explica"><b>Esqueceu o acesso?</b> Na versão real, a recuperação é feita em <b>duas etapas pelo número de telefone</b>:
(1) um código de uso único chega por SMS/WhatsApp no celular cadastrado da coordenadora e (2) a segunda administradora
confirma a troca. Nenhuma biometria é guardada. No protótipo não há senha nem credencial real.</p></div>"""
        return pagina("Administração", corpo, "/admin")

    def admin(self, aba="hoje"):
        s = self.estado
        alertas = riscos.todos(s)
        urgentes = [a for a in alertas if a.gravidade == "alta"]
        oc = ind.ocupacao(s.voluntarias, s.plano_semanal)
        tot = fin.totais(s.lancamentos)
        itens = [("hoje", "Hoje"), ("planejamento", "Planejamento"), ("alertas", f"Alertas ({len(alertas)})"),
                 ("equipe", "Equipe"), ("dinheiro", "Dinheiro"), ("atendimentos", "Atendimentos"),
                 ("metas", "Metas"), ("reunioes", "Reuniões")]
        aba = aba if aba in dict(itens) else "hoje"
        topo = f"""
<div class="cabeca"><h1>Olá, Célia</h1>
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
<a class="card atalho" href="/admin?aba=planejamento" style="display:block;margin-top:16px"><span class="rotulo">Plano de 2027</span>
<b>{len(s.planejamento.get('objetivos', []))} objetivos · {'aprovado ' if s.planejamento.get('status') == 'aprovado' else 'rascunho, aguardando sua aprovação'}</b>
<small> · ver missão, visão, metas e ações →</small></a>
<h2>Faça primeiro</h2>
{lista_alertas(urgentes[:3], compacto=True)}
<p><a href="/admin?aba=alertas">Ver todos os {len(alertas)} alertas →</a></p>"""

        elif aba == "planejamento":
            m = s.planejamento
            status = ('<span class="tag verde">aprovado pela coordenação</span>' if m.get("status") == "aprovado"
                      else '<span class="tag laranja">rascunho · aguardando aprovação</span>')
            origem = ("gerado pela conversa no WhatsApp" if m.get("origem") == "whatsapp"
                      else "gerado a partir da entrevista com a coordenação")
            objetivos = ""
            for i, o in enumerate(m.get("objetivos", []), 1):
                meta = o["meta"]
                meta_html = (f"<b>{e(meta['meta_smart'])}</b>"
                             f"{barra(meta['indicador'], float(meta['linha_base']), float(meta['alvo']), str(meta['linha_base']) + ' → ' + str(meta['alvo']))}"
                             if meta else "<span class='explica'>Meta a definir</span>")
                acoes = "".join(f"<li><b>{e(a['o_que'])}</b><br><small>Quem: {e(a['quem'])} · Quando: {e(a['quando'])}"
                                f" · Custo: {fin.brl(float(a['quanto_custa']))}</small></li>" for a in o["acoes"]) \
                    or "<li class='explica'>Ações a detalhar com o modelo 5W2H</li>"
                tarefas = "".join(f"<li>{e(t['tarefa'])} · <b>{e(t['responsavel'].split()[0]) if t['responsavel'] else 'sem responsável'}</b>"
                                  f" ({t['dia'][8:]}/{t['dia'][5:7]})</li>" for t in o["tarefas"]) \
                    or "<li class='explica'>Sem tarefas nesta semana</li>"
                objetivos += f"""<div class="card objetivo" style="margin-bottom:14px"><span class="num">{i}</span><b>{e(o['objetivo'])}</b>
<div class="fluxo"><div><span class="rotulo">Meta SMART</span>{meta_html}</div>
<div><span class="rotulo">Plano de ação (5W2H)</span><ul>{acoes}</ul></div>
<div><span class="rotulo">Tarefas desta semana</span><ul>{tarefas}</ul></div></div></div>"""
            aviso = f'<div class="alerta-item media">{e(m["aviso_horas"])}</div>' if m.get("aviso_horas") else ""
            corpo = f"""{topo}
<p class="explica">Matriz de planejamento estratégico: {origem}. {status}<br>
Para refazer, escreva <b>planejar</b> no WhatsApp: são 5 perguntas simples.</p>
<div class="matriz-topo"><div class="card"><span class="rotulo">Missão · por que existimos</span><p>{e(m.get('missao', ''))}</p></div>
<div class="card"><span class="rotulo">Visão · aonde queremos chegar</span><p>{e(m.get('visao', ''))}</p></div></div>
{aviso}
<h2>Objetivos → metas → ações → tarefas</h2>
{objetivos}
<p class="explica">Modelos usados: {', '.join(e(x['modelo']) for x in s.modelos)}.</p>"""

        elif aba == "atendimentos":
            por_prog = ind.atendimentos_por_programa(s.atendimentos)
            cards = ""
            for prog, serie in por_prog.items():
                valores = [v for _, v in serie if v is not None]
                if not valores:
                    continue
                maximo = max(valores)
                barras_p = "".join(barra(nome_mes(mes), v or 0, maximo, f"{v:.0f}" if v is not None else "sem registro",
                                         "" if v is not None else "alerta") for mes, v in serie if v is not None or prog != "Feira solidária")
                base_p = ind.linha_base(s.atendimentos, prog)
                cards += f'<div class="card"><span class="rotulo">{e(prog)}</span><div class="kpi">{base_p:.0f}<small style="font-size:.9rem;font-weight:400"> por mês, em média</small></div>{barras_p}</div>'
            corpo = f"""{topo}
<p class="explica">Relatórios de atendimento de 2026. Meses sem registro aparecem em laranja.</p>
<div class="grade dois">{cards}</div>"""

        elif aba == "alertas":
            grupos = [("alta", "Urgente"), ("media", "Atenção"), ("baixa", "Para acompanhar")]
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
                f"<td>{e(l['descricao'].replace('Via WhatsApp: ', ''))}</td>"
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
            contatos = "".join(f"<li>{e(c['nome'])} · quer {e(FORMAS_DE_AJUDAR.get(c['tipo'], ('ajudar',))[0].lower())} · {e(c['contato'])}</li>"
                               for c in s.contatos)
            soltos = [a.titulo.split(': ', 1)[-1] for a in alertas if "responsável" in a.titulo.lower()]
            atas_zap = ""
            for reg in s.atas_whatsapp:
                itens_ata = "".join(f"<li>{e(x['tarefa'])}: <b>{e(x['responsavel'] or 'sem responsável')}</b>"
                                    f"{' até ' + x['prazo'].strftime('%d/%m') if x['prazo'] else ''}</li>"
                                    for x in reg["ata"]["encaminhamentos"])
                atas_zap += f"<div class='card'><b>{e(reg['audio']['titulo'])}</b><ul>{itens_ata}</ul></div>"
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
        return pagina("Administração", corpo, "/admin")

    # -------------------------------------------------------------- whatsapp
    RAPIDAS = {
        "coordenadora": ["planejar", "alertas", "resumo", "pauta", "gastei 350 em barraca pra feira", "recebi 300 de doação"],
        "voluntaria": ["minhas tarefas", "não vou poder essa semana", "feito"],
        "mae": ["Meu filho fica muito agitado com barulho no mercado, o que eu faço?",
                "Como falo com a escola sobre a minha filha?"],
        "doador": ["relatório", "quero doar"],
    }
    AVATAR = {"coordenadora": "C", "voluntaria": "V", "mae": "M", "doador": "D"}

    def whatsapp(self, persona):
        persona = persona if persona in PERSONAS else "coordenadora"
        lista = ""
        for p, nome in PERSONAS.items():
            ultima = self.zap.conversas[p][-1]["texto"].replace("*", "").split("\n")[0] if self.zap.conversas[p] else ""
            lista += (f'<a class="{"on" if p == persona else ""}" href="/whatsapp?p={p}"><span class="av">{self.AVATAR[p]}</span>'
                      f'<span><span class="nm">{e(nome)}</span><br><span class="ult">{e(ultima)}</span></span></a>')
        msgs = "".join(f'<div class="msg {m["de"]}">{negrito_zap(e(m["texto"]))}<span class="h">{m["hora"]} </span></div>'
                       for m in self.zap.conversas[persona])

        def botao(texto, classe="", campo="texto"):
            return (f'<form method="post" action="/whatsapp"><input type="hidden" name="p" value="{persona}">'
                    f'<input type="hidden" name="{campo}" value="{e(texto)}"><button class="{classe}">{{rot}}</button></form>')

        sugestoes = []
        sugestao_plano = self.zap.sugestao_plano() if persona == "coordenadora" else None
        if sugestao_plano:
            sugestoes.append(botao(sugestao_plano).replace("{rot}", "Responder: " + e(sugestao_plano[:60]) + ("…" if len(sugestao_plano) > 60 else "")))
            sugestoes.append(botao("cancelar").replace("{rot}", "cancelar"))
        else:
            if persona == "coordenadora":
                sugestoes += [botao(a["id"], "audio", "audio").replace("{rot}", "" + e(a["titulo"])) for a in self.estado.audios]
                if self.zap.pendentes_sem_dono:
                    alvo = self.zap.pendentes_sem_dono[0]["tarefa"].split()[0].lower()
                    sugestoes.append(botao(f"{alvo}: Gabriela").replace("{rot}", e(f"{alvo}: Gabriela")))
                if self.estado.planejamento.get("origem") == "whatsapp" and self.estado.planejamento.get("status") == "rascunho":
                    sugestoes.append(botao("aprovar").replace("{rot}", "aprovar"))
            sugestoes += [botao(r).replace("{rot}", e(r)) for r in self.RAPIDAS[persona]]
        corpo = f"""
<div style="text-align:center;margin-bottom:18px"><h1>WhatsApp da Juntas</h1>
<p class="explica">Simulação para a demonstração. Escolha à esquerda quem está conversando e toque numa sugestão ou escreva.
Na versão real, todos falam com o mesmo número de WhatsApp da ONG.</p></div>
<div class="zapapp">
 <div class="zaplista"><div class="titulo">Conversas</div>{lista}</div>
 <div class="zapchat">
  <div class="zaptopo"><span class="av" style="font-size:15px;font-weight:700">J</span><div>Juntas Somos Mais Fortes<small>conversando com {e(PERSONAS[persona])}</small></div></div>
  <div class="zapmsgs" id="msgs">{msgs}</div>
  <div class="sugestoes"><span class="rotulo">Sugestões para a demo</span>{''.join(sugestoes)}</div>
  <form class="zapform" method="post" action="/whatsapp"><input type="hidden" name="p" value="{persona}">
  <input name="texto" placeholder="Digite uma mensagem" autocomplete="off" autofocus><button>Enviar</button></form>
 </div>
</div>
<script>var m=document.getElementById('msgs');m.scrollTop=m.scrollHeight;</script>"""
        return pagina("WhatsApp", corpo, "/whatsapp")


LOGO = Path(__file__).parent / "static" / "logo.png"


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
        if url.path == "/static/logo.png":
            dados_b = LOGO.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Content-Length", str(len(dados_b)))
            self.send_header("Cache-Control", "max-age=3600")
            self.end_headers()
            return self.wfile.write(dados_b)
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
                                           campos.get("mensagem", "").strip()[:400], campos.get("tempo", ""))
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
