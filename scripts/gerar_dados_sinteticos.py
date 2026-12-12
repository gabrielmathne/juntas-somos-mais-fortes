"""Gera os dados sintéticos complementares do protótipo.

TODOS OS DADOS GERADOS AQUI SÃO FICTÍCIOS. Foram criados pela equipe (com IA)
apenas para demonstrar o sistema. Não representam valores, pessoas ou documentos
reais da ONG. A geração é determinística: rodar de novo produz os mesmos arquivos.

Uso:  python scripts/gerar_dados_sinteticos.py
"""
import csv
import json
from pathlib import Path

DADOS = Path(__file__).resolve().parent.parent / "dados"

PROJETOS = {
    "Oficina de costura": 9000,
    "Roda de conversa": 3600,
    "Feira solidária": 6000,
    "Palestras de inclusão": 2400,
    "Administrativo": 4800,
}


def escrever(nome, cabecalho, linhas):
    with open(DADOS / nome, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cabecalho)
        w.writerows(linhas)


def lancamentos():
    linhas = []
    # Entradas mensais (doações de pessoas físicas e empresa parceira fictícia)
    doacao_pf = [1350, 1200, 1480, 1300, 1250, 1420, 1380, 1150, 1600, 1500, 1750, 900]
    for m, valor in enumerate(doacao_pf, start=1):
        dia = "05" if m < 12 else "05"
        linhas.append([f"2026-{m:02d}-{dia}", "entrada", "Geral", "doação pessoa física",
                       "Doações via PIX de apoiadoras (sintético)", valor])
        if m % 3 == 1:
            linhas.append([f"2026-{m:02d}-10", "entrada", "Geral", "doação empresa",
                           "Empresa Parceira A (fictícia) - apoio trimestral", 2000])
    linhas.append(["2026-09-30", "entrada", "Oficina de costura", "campanha",
                   "Campanha de doação de tecidos - parte em dinheiro (sintético)", 1500])
    linhas.append(["2026-11-20", "entrada", "Feira solidária", "doação empresa",
                   "Patrocínio da feira - Empresa Parceira B (fictícia)", 1200])

    # Saídas por projeto
    oficina_material = [620, 700, 580, 640, 600, 560, 540, 250, 720, 610, 690, 520]
    for m, valor in enumerate(oficina_material, start=1):
        linhas.append([f"2026-{m:02d}-08", "saida", "Oficina de costura", "material",
                       "Tecidos, linhas e aviamentos", valor])
        linhas.append([f"2026-{m:02d}-15", "saida", "Oficina de costura", "lanche",
                       "Lanche das participantes", 140 if m != 8 else 60])
        roda_lanche = 110 if m != 4 else 0
        if roda_lanche:
            linhas.append([f"2026-{m:02d}-25", "saida", "Roda de conversa", "lanche",
                           "Lanche da roda de conversa", roda_lanche])
        linhas.append([f"2026-{m:02d}-25", "saida", "Roda de conversa", "transporte",
                       "Vale-transporte para mães participantes", 90])
        linhas.append([f"2026-{m:02d}-03", "saida", "Administrativo", "comunicação",
                       "Internet e celular da coordenação", 130])
        linhas.append([f"2026-{m:02d}-03", "saida", "Administrativo", "material",
                       "Material de escritório", 55])
    # Feira solidária (concentrada em nov/dez) - propositalmente perto do orçamento
    feira = [
        ("2026-11-10", "estrutura", "Aluguel de tendas", 1900),
        ("2026-11-18", "divulgação", "Impressão de cartazes e panfletos", 450),
        ("2026-11-25", "material", "Material para as barracas", 1300),
        ("2026-12-02", "transporte", "Frete de mesas e produtos", 600),
        ("2026-12-08", "estrutura", "Som e extensões elétricas", 900),
        ("2026-12-10", "lanche", "Água e lanche das voluntárias", 600),
    ]
    for data, cat, desc, valor in feira:
        linhas.append([data, "saida", "Feira solidária", cat, desc, valor])
    # Palestras piloto de inclusão (out e nov)
    for data, desc, valor in [
        ("2026-10-16", "Ajuda de custo da profissional convidada (fictícia)", 300),
        ("2026-10-16", "Lanche da palestra", 120),
        ("2026-11-13", "Ajuda de custo da profissional convidada (fictícia)", 300),
        ("2026-11-13", "Lanche da palestra", 140),
    ]:
        cat = "convidada" if "custo" in desc else "lanche"
        linhas.append([data, "saida", "Palestras de inclusão", cat, desc, valor])
    linhas.sort(key=lambda l: l[0])
    escrever("financeiro_lancamentos_2026.csv",
             ["data", "tipo", "projeto", "categoria", "descricao", "valor"], linhas)


def orcamento():
    escrever("orcamento_2026.csv", ["projeto", "orcamento_anual"],
             [[p, v] for p, v in PROJETOS.items()])


def palestras():
    escrever("palestras_inclusao.csv",
             ["data", "tema", "formato", "participantes", "convidada", "status"], [
                 ["2026-10-16", "Rotina e previsibilidade em casa", "presencial na roda de conversa", 14,
                  "Profissional convidada (fictícia)", "realizada"],
                 ["2026-11-13", "Sobrecarga sensorial: como acolher em lugares cheios", "presencial + áudio no WhatsApp", 19,
                  "Profissional convidada (fictícia)", "realizada"],
                 ["2027-01-22", "Escola e inclusão: como conversar com a escola", "presencial + áudio no WhatsApp", "",
                  "a definir pela ONG", "planejada"],
                 ["2027-02-26", "Cuidar de quem cuida: o autocuidado das mães", "roda de conversa", "",
                  "a definir pela ONG", "planejada"],
             ])


def duvidas():
    escrever("duvidas_maes.csv", ["data", "tema", "duvida", "status"], [
        ["2026-11-27", "sobrecarga sensorial",
         "Como posso ajudar meu filho quando o barulho do mercado deixa ele muito agitado?", "na pauta"],
        ["2026-12-01", "escola e inclusão",
         "A escola não quer adaptar as atividades da minha filha. Com quem eu falo?", "na pauta"],
        ["2026-12-04", "rotina",
         "Como explicar para a família que mudar a rotina de repente faz mal pra ele?", "na pauta"],
        ["2026-12-09", "autocuidado",
         "Tem algum momento na ONG só para as mães conversarem?", "na pauta"],
    ])


def plano_semanal():
    # Semana de 14/12 a 18/12/2026 - tarefas sintéticas ligadas às metas
    escrever("plano_semanal.csv",
             ["tarefa", "responsavel", "dia", "horas", "meta_relacionada", "status"], [
                 ["Prestação de contas da feira", "Elaine Barbosa", "2026-12-14", 3, "M07", "a fazer"],
                 ["Oficina de costura (terça 14h)", "Daniela Alves", "2026-12-15", 4, "M06", "a fazer"],
                 ["Apoio na oficina de costura", "Gabriela Melo", "2026-12-15", 3, "M06", "a fazer"],
                 ["Atualizar lista de voluntárias reserva", "Bianca Lima", "2026-12-15", 2, "M04", "a fazer"],
                 ["Divulgar palestra de janeiro no grupo", "Natália Santana", "2026-12-16", 4, "M10", "a fazer"],
                 ["Fotos e depoimentos da feira", "Natália Santana", "2026-12-16", 4, "M07", "a fazer"],
                 ["Organizar pauta com dúvidas das mães", "Renata Dias", "2026-12-17", 2, "M01", "a fazer"],
                 ["Roda de conversa (última sexta)", "Ana Paula Souza", "2026-12-18", 3, "M01", "a fazer"],
                 ["Recolher barracas e materiais", "", "2026-12-14", 3, "M02", "a fazer"],
             ])


def metas_smart():
    escrever("metas_smart.csv",
             ["id", "origem", "objetivo", "meta_smart", "indicador", "linha_base", "alvo", "prazo", "responsavel"], [
                 ["S1", "M01; M08", "Atender mais mães com qualidade",
                  "Passar de ~51 para 75 atendimentos/mês somando oficinas e rodas até dez/2027",
                  "atendimentos por mês", 51, 75, "2027-12-31", "Joana"],
                 ["S2", "M06", "Oficinas sem cancelamento",
                  "Realizar 100% das oficinas de costura previstas em 2027 (nenhuma cancelada por falta de voluntária)",
                  "% de oficinas realizadas", 96, 100, "2027-12-31", "Célia"],
                 ["S3", "M04", "Organizar as voluntárias",
                  "Ter lista reserva com pelo menos 5 voluntárias ativas por habilidade crítica até mar/2027",
                  "voluntárias reserva", 0, 5, "2027-03-31", "Joana"],
                 ["S4", "M02; M09", "Feira como fonte de renda",
                  "Realizar 4 feiras em 2027 (trimestrais) antes de tentar feira mensal",
                  "feiras realizadas no ano", 1, 4, "2027-12-31", "Joana"],
                 ["S5", "M05; M07", "Transparência para doadores",
                  "Enviar relatório mensal de transparência a 100% dos apoiadores a partir de jan/2027",
                  "relatórios enviados no mês", 0, 12, "2027-12-31", "Elaine Barbosa"],
                 ["S6", "M10", "Inclusão e informação para as famílias",
                  "Realizar 6 palestras de inclusão em 2027 com média de 15 participantes",
                  "palestras realizadas", 2, 6, "2027-12-31", "Célia"],
                 ["S7", "M03", "Sede própria",
                  "Reservar 10% das doações mensais em fundo para a sede a partir de jan/2027",
                  "% das doações reservadas", 0, 10, "2029-12-31", "Joana"],
             ])


def plano_5w2h():
    # Template "Plano de ação 5W2H" (modelos_plano_acao.csv) aplicado às metas prioritárias
    escrever("plano_acao_5w2h.csv",
             ["meta", "o_que", "por_que", "onde", "quando", "quem", "como", "quanto_custa"], [
                 ["S2", "Montar lista reserva de facilitadoras de costura", "Oficina não pode ser cancelada por falta de voluntária",
                  "Sede emprestada / WhatsApp", "até 31/01/2027", "Joana + Daniela Alves", "Convite no grupo e na feira; cadastro pelo site", 0],
                 ["S2", "Escala mensal das terças com titular e reserva", "Saber com antecedência quem cobre cada oficina",
                  "WhatsApp da ONG", "todo dia 25", "Célia", "O sistema avisa ausência e sugere substituta", 0],
                 ["S2", "Comprar tecidos do 1º trimestre", "Garantir material sem estourar o orçamento",
                  "Loja de tecidos do bairro", "fev/2027", "Célia", "Lançar o gasto no WhatsApp", 1800],
                 ["S5", "Relatório mensal de transparência para apoiadores", "Doadores acompanham onde cada real foi aplicado",
                  "WhatsApp + página Transparência", "todo dia 5", "Elaine Barbosa", "Relatório gerado automaticamente; revisão de 10 min", 0],
                 ["S5", "Campanha de doação recorrente via PIX", "Ter receita previsível",
                  "Redes e WhatsApp", "mar/2027", "Natália Santana", "Mensagem com o painel de transparência", 150],
                 ["S4", "Calendário de 4 feiras trimestrais", "Crescer a feira sem sobrecarregar a equipe",
                  "Praça do bairro", "mar, jun, set, dez/2027", "Joana", "Autorização pedida com 60 dias de antecedência", 6000],
             ])


def audios():
    dados = [
        {
            "id": "reuniao-2026-12-09",
            "titulo": "Áudio da reunião de 09/12 (sintético)",
            "duracao": "1min42",
            "transcricao": (
                "Oi gente, resumo da reunião de hoje. "
                "O relatório para os apoiadores fica com Elaine até 20/12. "
                "A divulgação da palestra de janeiro fica com Natália até 18/12. "
                "O cartaz da feira fica com Bianca até 25/11. "
                "A lista de voluntárias reserva fica com Carla até 30/12. "
                "As barracas da feira, ninguém ficou responsável. "
                "Ah, e a gente vai precisar gastar uns 400 reais em tecido pra oficina."
            ),
        },
        {
            "id": "reuniao-2026-12-11",
            "titulo": "Áudio da reunião de 11/12 (sintético)",
            "duracao": "0min58",
            "transcricao": (
                "Reunião rápida antes da feira. "
                "A montagem das barracas fica com Gabriela até 12/12. "
                "O recolhimento das doações de tecido fica com Daniela até 19/12. "
                "A fotografia da feira, ninguém ficou responsável."
            ),
        },
    ]
    with open(DADOS / "audios_reuniao_sinteticos.json", "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    lancamentos()
    orcamento()
    palestras()
    duvidas()
    plano_semanal()
    metas_smart()
    plano_5w2h()
    audios()
    print("Dados sintéticos gerados em", DADOS)
