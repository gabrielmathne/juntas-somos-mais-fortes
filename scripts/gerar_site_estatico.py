"""Gera a versão ONLINE (estática) do protótipo para o GitHub Pages.

A banca abre um link, sem instalar nada. Cada página é renderizada pelo mesmo código
do servidor (app/web.py). O WhatsApp vira uma DEMO ROTEIRIZADA: as respostas foram
produzidas agora pelo bot real (app/nucleo/whatsapp.py) e são reproduzidas no navegador.

Uso:  python scripts/gerar_site_estatico.py [pasta_saida]     (padrão: site/)
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from app.web import App, PERSONAS, negrito_zap, pagina  # noqa: E402

ABAS_ADMIN = ["hoje", "planejamento", "alertas", "equipe", "dinheiro", "atendimentos", "metas", "reunioes"]
ABAS_TRANSP = ["resumo", "projetos", "metas", "atendimentos"]

# Roteiro da demo: (persona, rótulo do botão, mensagem ou ("audio", id))
ROTEIRO = {
    "coordenadora": [
        "planejar",
        "A gente existe pra que nenhuma mulher daqui precise depender de ninguém pra colocar comida em casa.",
        "Queria ter um espaço nosso, sabe? E atender o dobro de mulheres. Ah, e ter a feira todo mês, não só no Natal.",
        "Tudo é prioridade, né… as oficinas, a feira, arrumar dinheiro, organizar as voluntárias. Talvez as oficinas primeiro.",
        "Pela história das mulheres. A Rosa abriu o próprio salão! Mas número mesmo a gente não tem direito.",
        "Acho que umas 30 horas por semana",
        "aprovar",
        ("audio", "reuniao-2026-12-09"),
        "barracas: Gabriela",
        "gastei 350 em barraca pra feira",
        "alertas",
        "resumo",
    ],
    "mae": ["Meu filho fica muito agitado com barulho no mercado, o que eu faço?"],
    "voluntaria": ["minhas tarefas", "não vou poder essa semana"],
    "doador": ["relatório"],
}


def rota_para_arquivo(href):
    """Converte links do servidor em arquivos estáticos."""
    m = re.match(r"^/([\w-]*)(?:\?(\w+)=([\w-]+))?$", href)
    if not m:
        return href
    caminho, chave, valor = m.groups()
    if caminho == "":
        return "index.html"
    if caminho == "transparencia":
        return "transparencia.html" if not valor or valor == "resumo" else f"transparencia-{valor}.html"
    if caminho == "admin":
        return f"gestao-{valor}.html" if valor else "gestao.html"
    if caminho == "whatsapp":
        return f"whatsapp-{valor or 'coordenadora'}.html"
    if caminho == "acessibilidade":
        return "inclusao.html"
    if caminho == "quero-ajudar":
        return "quero-ajudar.html"
    return href


AVISO_ONLINE = ('<div class="faixa" style="background:#e9f7ef;color:#14532d;border-color:#bfe5cd">'
                'Versão online para avaliação · gerada automaticamente do código · '
                'o WhatsApp funciona como demonstração guiada</div>')


def estatizar(pagina_html):
    pagina_html = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{rota_para_arquivo(m.group(1))}"', pagina_html)
    pagina_html = pagina_html.replace('href="/admin/entrar"', 'href="gestao-hoje.html"')
    pagina_html = pagina_html.replace('href="/admin/sair"', 'href="gestao.html"')
    pagina_html = pagina_html.replace('src="/static/logo.png"', 'src="logo.png"')
    pagina_html = pagina_html.replace("<main>", AVISO_ONLINE + "<main>", 1)
    # formulário "Quero ajudar": envio simulado no navegador
    pagina_html = pagina_html.replace(
        '<form class="campos card" method="post" action="/quero-ajudar"',
        '<form class="campos card" onsubmit="event.preventDefault();alert(\'Obrigada! Na versão online o envio é simulado. '
        'No sistema completo, a coordenadora recebe este contato na hora pelo WhatsApp.\');this.reset();"')
    return pagina_html


def bolhas(msgs):
    return "".join(
        f'<div class="msg {m["de"]}">{negrito_zap(html.escape(m["texto"]))}<span class="h">{m["hora"]} </span></div>'
        for m in msgs)


def gravar_roteiro(app):
    """Roda o roteiro no bot real e guarda, para cada passo, as mensagens novas."""
    zap = app.zap
    iniciais = {p: list(zap.conversas[p]) for p in PERSONAS}
    passos = {p: [] for p in PERSONAS}
    for persona in ["coordenadora", "mae", "voluntaria", "doador"]:
        for item in ROTEIRO[persona]:
            antes = {p: len(zap.conversas[p]) for p in PERSONAS}
            if isinstance(item, tuple):
                audio = next(a for a in app.estado.audios if a["id"] == item[1])
                zap.receber(persona, audio_id=item[1])
                rotulo = "" + audio["titulo"]
            else:
                zap.receber(persona, item)
                rotulo = item if len(item) <= 70 else item[:67] + "…"
            novas = zap.conversas[persona][antes[persona]:]
            avisos = [m["texto"] for p in PERSONAS if p != persona for m in zap.conversas[p][antes[p]:]]
            passos[persona].append({"rotulo": rotulo, "html": bolhas(novas),
                                    "avisos": avisos})
    return iniciais, passos


def pagina_whatsapp(persona, iniciais, passos):
    lista = "".join(
        f'<a class="{"on" if p == persona else ""}" href="whatsapp-{p}.html"><span class="av">{App.AVATAR[p]}</span>'
        f'<span><span class="nm">{html.escape(n)}</span><br><span class="ult">{len(passos[p])} {'passo' if len(passos[p]) == 1 else 'passos'} de demonstração</span></span></a>'
        for p, n in PERSONAS.items())
    dados = json.dumps(passos[persona], ensure_ascii=False).replace("</", "<\\/")
    corpo = f"""
<div style="text-align:center;margin-bottom:18px"><h1>WhatsApp da Juntas</h1>
<p class="explica">Demonstração guiada: toque no botão verde para enviar a próxima mensagem. As respostas foram geradas pelo bot real
do sistema. Troque de pessoa na lista à esquerda.</p></div>
<div class="zapapp">
 <div class="zaplista"><div class="titulo">Conversas</div>{lista}</div>
 <div class="zapchat">
  <div class="zaptopo"><span class="av" style="font-size:22px"></span><div>Juntas Somos Mais Fortes<small>conversando com {html.escape(PERSONAS[persona])}</small></div></div>
  <div class="zapmsgs" id="msgs">{bolhas(iniciais[persona])}</div>
  <div class="sugestoes"><span class="rotulo" id="contador">Demonstração</span><span id="botoes"></span></div>
  <form class="zapform" id="form"><input id="campo" placeholder="Toque na sugestão acima para continuar a demonstração" autocomplete="off">
  <button>Enviar</button></form>
 </div>
</div>
<script>
const passos={dados};let i=0;const msgs=document.getElementById('msgs'),botoes=document.getElementById('botoes'),contador=document.getElementById('contador');
function hora(){{return new Date().toTimeString().slice(0,5)}}
function rolar(){{msgs.scrollTop=msgs.scrollHeight}}
function desenhar(){{
  if(i>=passos.length){{contador.textContent='Fim da demonstração desta conversa';
    botoes.innerHTML='<button onclick="location.reload()">Recomeçar</button> <a href="gestao-hoje.html"><button>Ver o painel da gestora →</button></a>';return}}
  contador.textContent='Passo '+(i+1)+' de '+passos.length;
  botoes.innerHTML='';const b=document.createElement('button');b.className='audio';b.textContent=''+passos[i].rotulo;b.onclick=avancar;botoes.appendChild(b);
}}
function avancar(){{
  const p=passos[i];const div=document.createElement('div');div.innerHTML=p.html;const filhos=[...div.children];
  if(filhos.length){{msgs.appendChild(filhos.shift());rolar()}}
  let atraso=700;filhos.forEach(f=>{{setTimeout(()=>{{msgs.appendChild(f);rolar()}},atraso);atraso+=700}});
  p.avisos.forEach(a=>setTimeout(()=>{{const n=document.createElement('div');n.className='msg bot';n.style.background='#fff7d6';
    n.textContent='Aviso enviado para a coordenadora: '+a.replace(/\\*/g,'');msgs.appendChild(n);rolar()}},atraso));
  i++;setTimeout(desenhar,atraso);botoes.innerHTML='';
}}
document.getElementById('form').onsubmit=e=>{{e.preventDefault();if(i<passos.length)avancar();document.getElementById('campo').value=''}};
desenhar();rolar();
</script>"""
    return estatizar(pagina("WhatsApp", corpo, "/whatsapp"))


def gerar(saida):
    saida = Path(saida)
    if saida.exists():
        shutil.rmtree(saida)
    saida.mkdir(parents=True)
    app = App()
    iniciais, passos = gravar_roteiro(app)
    arquivos = {}
    for p in PERSONAS:
        arquivos[f"whatsapp-{p}.html"] = pagina_whatsapp(p, iniciais, passos)
    # As demais páginas mostram o estado DEPOIS da demonstração (plano aprovado, ata, gasto, dúvida)
    arquivos["index.html"] = estatizar(app.inicio())
    arquivos["inclusao.html"] = estatizar(app.acessibilidade())
    arquivos["quero-ajudar.html"] = estatizar(app.quero_ajudar())
    for aba in ABAS_TRANSP:
        arquivos[rota_para_arquivo(f"/transparencia?aba={aba}")] = estatizar(app.transparencia(aba))
    for aba in ABAS_ADMIN:
        arquivos[f"gestao-{aba}.html"] = estatizar(app.admin(aba))
    arquivos["gestao.html"] = estatizar(app.admin_entrada())
    for nome, conteudo in arquivos.items():
        (saida / nome).write_text(conteudo, encoding="utf-8")
    (saida / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy(RAIZ / "app" / "static" / "logo.png", saida / "logo.png")
    return sorted(arquivos)


if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else str(RAIZ / "site")
    nomes = gerar(destino)
    print(f"{len(nomes)} páginas geradas em {destino}")
