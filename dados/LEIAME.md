# Dados: todos SINTÉTICOS (fictícios)

Nenhum arquivo desta pasta contém dados reais. Data de referência do cenário: 12/12/2026.

## Fornecidos pelo desafio (zip "Desafio1_Da_intencao_ao_plano_dados_sinteticos")
`perfil_organizacao.csv`, `entrevista_gestora_transcricao.csv`, `atas_reunioes.csv`, `metas_rascunho.csv`,
`voluntarias.csv`, `iniciativas_em_curso.csv`, `relatorios_atendimento_2026.csv`, `modelos_plano_acao.csv`.
Mantidos sem alteração.

## Criados pela equipe com IA (gerados por `scripts/gerar_dados_sinteticos.py`)
| Arquivo | Conteúdo | Por que foi criado |
|---|---|---|
| `financeiro_lancamentos_2026.csv` | Entradas e saídas de 2026 por projeto e categoria | Não havia dado financeiro. Necessário para a transparência |
| `orcamento_2026.csv` | Orçamento anual por projeto | Alertas de orçamento |
| `palestras_inclusao.csv` | Palestras realizadas e planejadas | Frente "Educação e Inclusão" da apresentação da ONG |
| `duvidas_maes.csv` | Dúvidas anônimas de mães | Demonstrar a pauta da reunião |
| `plano_semanal.csv` | Tarefas da semana de 14 a 18/12 | Capacidade e sobrecarga |
| `metas_smart.csv` | Metas SMART derivadas de `metas_rascunho.csv` | Rascunho para aprovação da ONG |
| `plano_acao_5w2h.csv` | Planos de ação 5W2H (template do desafio) para as metas S2, S4 e S5 | Converter objetivos em ações |
| `audios_reuniao_sinteticos.json` | Transcrições de áudios de reunião | Simular a transcrição de voz |

Nomes de empresas ("Empresa Parceira A/B") e de profissionais são fictícios. Os nomes de voluntárias vêm do CSV sintético do desafio.
