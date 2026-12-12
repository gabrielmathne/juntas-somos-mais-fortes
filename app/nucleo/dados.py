"""Carregamento dos dados sintéticos e estado da aplicação (em memória)."""
import csv
import json
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

PASTA_DADOS = Path(__file__).resolve().parent.parent.parent / "dados"

# Data de referência do cenário do desafio ("hoje").
HOJE = date(2026, 12, 12)
PROXIMA_REUNIAO = date(2026, 12, 16)


def ler_csv(nome, pasta=PASTA_DADOS):
    with open(Path(pasta) / nome, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def numero(valor):
    """Converte texto em número; vazio vira None (dado não registrado)."""
    if valor is None or str(valor).strip() == "":
        return None
    return float(str(valor).replace(",", "."))


@dataclass
class Estado:
    """Tudo o que o sistema sabe. Os dados de origem nunca são alterados no disco:
    novos registros (gastos, dúvidas, contatos, atas) ficam em memória."""

    perfil: dict
    voluntarias: list
    atas: list
    iniciativas: list
    metas_rascunho: list
    metas_smart: list
    atendimentos: list
    modelos: list
    lancamentos: list
    orcamento: dict
    palestras: list
    duvidas: list
    plano_semanal: list
    audios: list
    entrevista: list
    plano_5w2h: list = field(default_factory=list)
    planejamento: dict = field(default_factory=dict)
    contatos: list = field(default_factory=list)
    atas_whatsapp: list = field(default_factory=list)
    notificacoes: list = field(default_factory=list)
    ausencias: list = field(default_factory=list)


def carregar(pasta=PASTA_DADOS):
    pasta = Path(pasta)
    perfil = {l["campo"]: l["valor"] for l in ler_csv("perfil_organizacao.csv", pasta)}
    lancamentos = ler_csv("financeiro_lancamentos_2026.csv", pasta)
    for l in lancamentos:
        l["valor"] = float(l["valor"])
    orcamento = {l["projeto"]: float(l["orcamento_anual"])
                 for l in ler_csv("orcamento_2026.csv", pasta)}
    with open(pasta / "audios_reuniao_sinteticos.json", encoding="utf-8") as f:
        audios = json.load(f)
    return Estado(
        perfil=perfil,
        voluntarias=ler_csv("voluntarias.csv", pasta),
        atas=ler_csv("atas_reunioes.csv", pasta),
        iniciativas=ler_csv("iniciativas_em_curso.csv", pasta),
        metas_rascunho=ler_csv("metas_rascunho.csv", pasta),
        metas_smart=ler_csv("metas_smart.csv", pasta),
        atendimentos=ler_csv("relatorios_atendimento_2026.csv", pasta),
        modelos=ler_csv("modelos_plano_acao.csv", pasta),
        lancamentos=lancamentos,
        orcamento=orcamento,
        palestras=ler_csv("palestras_inclusao.csv", pasta),
        duvidas=ler_csv("duvidas_maes.csv", pasta),
        plano_semanal=ler_csv("plano_semanal.csv", pasta),
        audios=audios,
        entrevista=ler_csv("entrevista_gestora_transcricao.csv", pasta),
        plano_5w2h=ler_csv("plano_acao_5w2h.csv", pasta),
    )
