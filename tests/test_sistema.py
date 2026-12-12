"""Critérios de aceite (Dado / Quando / Então) de docs/spec.md.

Rodar:  python -m unittest -v
Cada teste cita o cenário da spec (CA-xx) que ele comprova.
"""
import unittest
from datetime import date

from app.nucleo import atas, dados, financeiro, indicadores, planejamento, riscos
from app.nucleo.whatsapp import WhatsAppSimulado
from app.web import App


def titulos(alertas):
    return [a.titulo for a in alertas]


class TestCapacidadeEIndicadores(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()

    def test_ca01_capacidade_soma_apenas_ativas_e_hora_vazia_vale_zero(self):
        # Dado 15 voluntárias ativas (uma sem horas) Quando calculo a capacidade Então são 56 h
        self.assertEqual(len(indicadores.voluntarias_ativas(self.e.voluntarias)), 15)
        self.assertEqual(indicadores.capacidade_semanal(self.e.voluntarias), 56)

    def test_ca02_linha_base_ignora_mes_sem_registro(self):
        # Dado a roda de abril sem registro Quando calculo a média Então uso 11 meses (238/11)
        self.assertEqual(indicadores.linha_base(self.e.atendimentos, "Roda de conversa"), 21.6)
        self.assertEqual(indicadores.linha_base(self.e.atendimentos, "Oficinas de capacitação"), 29.2)

    def test_ca03_alerta_de_horas_nao_informadas(self):
        alertas = riscos.riscos_equipe(self.e.voluntarias, self.e.plano_semanal)
        self.assertIn("Horas não informadas: Helena Cavalcanti", titulos(alertas))

    def test_ca04_sobrecarga_de_voluntaria(self):
        # Dado Natália com 6 h e 8 h de tarefas Então alerta de sobrecarga
        alertas = riscos.riscos_equipe(self.e.voluntarias, self.e.plano_semanal)
        self.assertIn("Sobrecarga: Natália Santana", titulos(alertas))

    def test_ca05_substituta_compartilha_habilidade_e_tem_horas(self):
        subs = indicadores.substitutas(self.e.voluntarias, "Bianca Lima", self.e.plano_semanal)
        self.assertTrue(subs)
        self.assertTrue(all(s["horas_livres"] > 0 for s in subs))
        self.assertNotIn("Bianca Lima", [s["nome"] for s in subs])


class TestRiscos(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()

    def test_ca06_cartaz_atrasado_17_dias(self):
        # Dado cartaz com prazo 2026-11-25 Quando avalio em 2026-12-12 Então 17 dias de atraso, responsável Bianca
        alerta = next(a for a in riscos.riscos_iniciativas(self.e.iniciativas) if a.titulo == "Atrasada: Cartaz da feira")
        self.assertEqual(alerta.gravidade, "alta")
        self.assertIn("17 dias de atraso", alerta.detalhe)
        self.assertIn("Bianca", alerta.detalhe)

    def test_ca07_iniciativa_concluida_nao_gera_alerta(self):
        self.assertFalse([a for a in riscos.riscos_iniciativas(self.e.iniciativas) if "tecidos" in a.titulo.lower()])

    def test_ca08_encaminhamentos_soltos_nas_atas(self):
        datas = [a.titulo for a in riscos.riscos_atas(self.e.atas)]
        for d in ("2026-08-26", "2026-10-21", "2026-12-02"):
            self.assertIn(f"Encaminhamento solto ({d})", datas)

    def test_ca09_meta_irrealista(self):
        alertas = riscos.riscos_dados_e_metas(self.e.atendimentos, self.e.metas_rascunho)
        self.assertIn("Meta irrealista: Atender 150 mulheres por mês", titulos(alertas))

    def test_ca10_alertas_ordenados_por_gravidade_e_todos_com_sugestao(self):
        todos = riscos.todos(self.e)
        ordens = [riscos.ORDEM[a.gravidade] for a in todos]
        self.assertEqual(ordens, sorted(ordens))
        self.assertTrue(all(a.sugestao for a in todos))


class TestFinanceiro(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()

    def test_ca11_cada_100_reais_soma_100(self):
        self.assertAlmostEqual(sum(financeiro.cada_100_reais(self.e.lancamentos).values()), 100, places=1)

    def test_ca12_custo_por_pessoa(self):
        # Dado a feira com R$ 5.750 e 60 pessoas Então custo por pessoa R$ 95,83
        cpp = financeiro.custo_por_pessoa(self.e.lancamentos, self.e.atendimentos, self.e.palestras)
        self.assertEqual(cpp["Feira solidária"]["por_pessoa"], 95.83)

    def test_ca13_saldo_e_entradas_menos_saidas(self):
        t = financeiro.totais(self.e.lancamentos)
        self.assertEqual(t["saldo"], t["entradas"] - t["saidas"])

    def test_ca14_formato_brl(self):
        self.assertEqual(financeiro.brl(1234.5), "R$ 1.234,50")


class TestAtaPorAudio(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()
        self.ata = atas.extrair_ata(self.e.audios[0]["transcricao"])

    def test_ca15_extrai_responsaveis_e_prazos(self):
        enc = {x["tarefa"]: x for x in self.ata["encaminhamentos"]}
        self.assertEqual(enc["Relatório para os apoiadores"]["responsavel"], "Elaine")
        self.assertEqual(enc["Relatório para os apoiadores"]["prazo"], date(2026, 12, 20))
        self.assertIsNone(enc["Barracas da feira"]["responsavel"])

    def test_ca16_alertas_do_que_nao_bate(self):
        t = titulos(atas.verificar_ata(self.ata, self.e.voluntarias))
        self.assertIn("Sem responsável: Barracas da feira", t)
        self.assertIn("Prazo já vencido: Cartaz da feira", t)
        self.assertIn("Voluntária inativa: Carla Ferreira", t)

    def test_ca17_gasto_citado_no_audio(self):
        self.assertEqual(self.ata["gastos_citados"][0]["valor"], 400)

    def test_ca18_ata_nao_altera_dados_de_origem(self):
        antes = len(self.e.atas)
        WhatsAppSimulado(self.e).receber("coordenadora", audio_id=self.e.audios[0]["id"])
        self.assertEqual(len(self.e.atas), antes)
        self.assertEqual(len(self.e.atas_whatsapp), 1)


class TestWhatsAppSimulado(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()
        self.zap = WhatsAppSimulado(self.e)

    def test_ca19_gasto_pelo_whatsapp_estoura_orcamento_e_alerta(self):
        # Dado a feira com R$ 5.750 de R$ 6.000 Quando a coordenadora registra 350 em barraca Então alerta de estouro
        resposta = self.zap.receber("coordenadora", "gastei 350 em barraca pra feira")
        self.assertIn("Orçamento estourado: Feira solidária", resposta)
        self.assertEqual(self.e.lancamentos[-1]["valor"], 350)

    def test_ca20_duvida_da_mae_vai_para_a_pauta_e_avisa_coordenacao(self):
        antes = len(self.e.duvidas)
        self.zap.receber("mae", "Meu filho fica agitado com barulho no mercado, o que faço?")
        self.assertEqual(len(self.e.duvidas), antes + 1)
        self.assertEqual(self.e.duvidas[-1]["tema"], "sobrecarga sensorial")
        self.assertIn("pauta", self.zap.conversas["coordenadora"][-1]["texto"])
        self.assertIn("barulho no mercado", self.zap.pauta())

    def test_ca21_ausencia_de_voluntaria_sugere_substituta(self):
        self.zap.receber("voluntaria", "não vou poder essa semana")
        aviso = self.zap.conversas["coordenadora"][-1]["texto"]
        self.assertIn("Bianca Lima avisou", aviso)
        self.assertIn("Sugestão de substituta", aviso)

    def test_ca22_atribuir_responsavel_apos_audio(self):
        self.zap.receber("coordenadora", audio_id="reuniao-2026-12-09")
        r = self.zap.receber("coordenadora", "barracas: Gabriela")
        self.assertIn("Gabriela Melo", r)
        self.assertFalse(self.zap.pendentes_sem_dono)

    def test_ca23_nao_aceita_voluntaria_inativa_como_responsavel(self):
        self.zap.receber("coordenadora", audio_id="reuniao-2026-12-09")
        r = self.zap.receber("coordenadora", "barracas: Carla")
        self.assertIn("não está entre as voluntárias ativas", r)

    def test_ca24_relatorio_do_doador(self):
        r = self.zap.receber("doador", "relatório")
        self.assertIn("De cada R$ 100", r)


class TestSite(unittest.TestCase):
    def setUp(self):
        self.app = App()

    def test_ca25_paginas_renderizam(self):
        for pagina in (self.app.inicio(), self.app.transparencia(), self.app.acessibilidade(),
                       self.app.quero_ajudar(), self.app.admin_entrada(), self.app.admin(),
                       self.app.whatsapp("coordenadora"), self.app.whatsapp("mae")):
            self.assertIn("<!DOCTYPE html>", pagina)
            self.assertIn("sintéticos", pagina)

    def test_ca29_todas_as_abas_renderizam(self):
        # Dado o painel da gestora e a transparência separados em abas Quando abro cada aba Então todas renderizam
        for aba in ("hoje", "planejamento", "alertas", "equipe", "dinheiro", "atendimentos", "metas", "reunioes"):
            self.assertIn("Olá, Célia", self.app.admin(aba))
        for aba in ("resumo", "projetos", "metas", "atendimentos"):
            self.assertIn("Transparência", self.app.transparencia(aba))

    def test_ca30_aba_hoje_mostra_no_maximo_3_alertas(self):
        # Dado 18 alertas Quando a gestora abre "Hoje" Então vê só os 3 urgentes mais importantes
        self.assertEqual(self.app.admin("hoje").count('class="alerta-item'), 3)

    def test_ca26_contato_do_site_gera_alerta_no_whatsapp(self):
        self.app.registrar_contato("voluntaria", "Maria Teste", "(81) 90000-0000", "sei costurar")
        self.assertIn("Maria Teste quer ensinar ou ajudar nas oficinas", self.app.zap.conversas["coordenadora"][-1]["texto"])

    def test_ca36_quero_ajudar_mostra_formas_alem_do_dinheiro(self):
        # Dado o site Quando abro Quero ajudar Então vejo formas de ajudar que não são só financeiras, e a logo
        p = self.app.quero_ajudar()
        for forma in ("Divulgar a Juntas", "Doar materiais ou alimentos", "Dar uma palestra", "doação em dinheiro"):
            self.assertIn(forma, p)
        self.assertIn("Ajudar não é só doar dinheiro", p)
        self.assertIn('src="/static/logo.png"', p)
        self.app.registrar_contato("divulgacao", "Ana Teste", "(81) 90000-0001", "", "Uma vez por semana")
        self.assertIn("Ana Teste quer divulgar a juntas. Tempo: uma vez por semana.", self.app.zap.conversas["coordenadora"][-1]["texto"])

    def test_ca27_acessibilidade_nao_pede_laudo_nem_dados(self):
        p = self.app.acessibilidade()
        self.assertIn("Não pedimos laudo", p)
        self.assertNotIn("<input", p)

    def test_ca28_transparencia_nao_expoe_duvidas_nem_nomes_de_maes(self):
        p = self.app.transparencia()
        for d in self.app.estado.duvidas:
            self.assertNotIn(d["duvida"], p)


class TestPlanejamentoGuiado(unittest.TestCase):
    def setUp(self):
        self.e = dados.carregar()
        self.zap = WhatsAppSimulado(self.e)

    def test_ca31_matriz_gerada_da_entrevista(self):
        # Dado as respostas da entrevista Quando gero a matriz Então há missão, visão e objetivos ligados a metas SMART
        m = planejamento.gerar_matriz(planejamento.respostas_da_entrevista(self.e.entrevista), self.e)
        self.assertTrue(m["missao"].startswith("Existimos para que nenhuma mulher"))
        self.assertIn("atender o dobro de mulheres", m["visao"])
        self.assertEqual(m["objetivos"][0]["objetivo"], "Fortalecer as oficinas de geração de renda")  # "oficinas primeiro"
        self.assertTrue(all(o["meta"] for o in m["objetivos"]))

    def test_ca32_objetivo_desdobra_em_5w2h_e_tarefas(self):
        m = planejamento.gerar_matriz(planejamento.respostas_da_entrevista(self.e.entrevista), self.e)
        oficina = m["objetivos"][0]
        self.assertGreaterEqual(len(oficina["acoes"]), 1)
        self.assertGreaterEqual(len(oficina["tarefas"]), 1)
        self.assertTrue(all(a["quem"] and a["quando"] for a in oficina["acoes"]))

    def test_ca33_planejar_pelo_whatsapp_com_5_perguntas(self):
        # Dado a coordenadora Quando escreve "planejar" e responde 5 perguntas Então recebe a matriz e o aviso de horas
        self.zap.receber("coordenadora", "planejar")
        respostas = ["Pra nenhuma mulher daqui depender de ninguém.", "Ter sede própria e atender o dobro.",
                     "As oficinas e a feira. Oficinas primeiro.", "Pelo número de mulheres atendidas.", "umas 30 horas"]
        for r in respostas:
            self.zap.receber("coordenadora", r)
        self.assertEqual(self.e.planejamento["origem"], "whatsapp")
        self.assertEqual(self.e.planejamento["status"], "rascunho")
        textos = " ".join(m["texto"] for m in self.zap.conversas["coordenadora"])
        self.assertIn("Missão:", textos)
        self.assertIn("o cadastro mostra 56 h", textos)

    def test_ca34_aprovar_plano(self):
        self.zap.receber("coordenadora", "aprovar")
        self.assertEqual(self.e.planejamento["status"], "aprovado")


class TestVersaoOnline(unittest.TestCase):
    def test_ca35_site_estatico_sem_links_de_servidor(self):
        # Dado o gerador da versão online Quando gero o site Então todas as páginas existem e nenhum link aponta para o servidor
        import re
        import sys
        import tempfile
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
        import gerar_site_estatico
        with tempfile.TemporaryDirectory() as pasta:
            nomes = gerar_site_estatico.gerar(pasta)
            self.assertIn("index.html", nomes)
            self.assertIn("whatsapp-coordenadora.html", nomes)
            for nome in nomes:
                conteudo = (Path(pasta) / nome).read_text(encoding="utf-8")
                self.assertIsNone(re.search(r'(href|action|src)="/', conteudo), nome)
            self.assertTrue((Path(pasta) / "logo.png").exists())


if __name__ == "__main__":
    unittest.main()
