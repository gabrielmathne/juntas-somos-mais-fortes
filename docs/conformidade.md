# Conformidade com o edital nº 01/2026 e com o Desafio 01

> Verificação item a item das regras, dos critérios de avaliação e dos requisitos do desafio, com a evidência de onde cada um é atendido.

## 1. Regras do jogo
| Regra | Situação | Evidência |
|---|---|---|
| **1. Todo código gerado por IA**, com evidência em `docs/prompts.md` | Atendida | Todo código, script, dado sintético complementar e configuração foi gerado pelo Claude Code. O histórico real está em [`prompts.md`](prompts.md). |
| **2. Somente dados sintéticos** (LGPD) | Atendida | Dados do desafio + dados criados pela equipe, todos fictícios ([`dados/LEIAME.md`](../dados/LEIAME.md)). Nenhuma chave de API, nenhum dado pessoal real. O site avisa em todas as páginas. |
| **3. Entregáveis completos:** repositório **público** no GitHub com `docs/spec.md`, `docs/prompts.md` e `docs/charter.md` | Publicado | [`spec.md`](spec.md), [`prompts.md`](prompts.md), [`charter.md`](charter.md). Repositório público: https://github.com/gabrielmathne/juntas-somos-mais-fortes · site: https://gabrielmathne.github.io/juntas-somos-mais-fortes/ |
| **4. Prazo improrrogável:** formulário com o link do repositório **entre 15h00 e 15h05** | Ação da equipe | Enviar o link no formulário exatamente nessa janela. |
| Desclassificação: fora do prazo, incompleta ou plágio | Cuidado tomado | Solução original, sem reaproveitar o código didático do webinar (DoaCerto). Os três arquivos obrigatórios existem. |

## 2. Requisitos do Desafio 01 (Planejamento estratégico e gestão de projetos)
| O que a solução precisa ter | Onde está |
|---|---|
| **1.** Guiar o gestor com **perguntas simples** para gerar a **matriz de planejamento estratégico: missão, visão, objetivos e metas** | WhatsApp → Coordenadora → `planejar`: 5 perguntas, a matriz gerada e a aprovação com `aprovar`. Painel → aba **Planejamento**. Testes CA-31, CA-33 e CA-34. |
| **2.** Converter grandes objetivos em **planos de ação visuais e tarefas semanais**, a partir de **templates** | Aba **Planejamento**: objetivo → meta SMART → plano **5W2H** (template de `modelos_plano_acao.csv`) → tarefas da semana. Aba **Equipe**: plano semanal com responsável, dia e horas. Teste CA-32. |
| **3.** **Design simplificado** para quem tem pouca familiaridade com tecnologia | WhatsApp como interface, sem app e sem senha. Painel em abas, com a tela "Hoje" mostrando 4 números e 3 alertas. Linguagem simples, sem jargão. Teste CA-30. |
| **4.** **Centralizar atas, metas e relatórios de atendimento** em um único painel | Painel da gestora: abas **Reuniões** (atas e pauta), **Metas**, **Atendimentos** (relatórios de 2026), **Alertas**, **Dinheiro** e **Equipe**. Teste CA-29. |
| Extra do PDF do desafio: **alertas de risco** com sugestão | Alertas gerados por regras testadas (18 no cenário de hoje), todos com sugestão do que fazer (CA-06 a CA-10, CA-16, CA-19). |
| Extra do PDF do desafio: **captação por texto ou áudio** | Áudio da reunião → ata com responsáveis, prazos e alertas (CA-15 a CA-18, CA-22). |
| Extra do PDF do desafio: **checar as horas reais da equipe** | Capacidade de 56 h × plano semanal. A 5ª pergunta do planejamento compara a estimativa com o cadastro (CA-01, CA-04, CA-33). |

## 3. Critérios de avaliação: onde cada um é demonstrado
| Critério (peso) | O que a banca encontra |
|---|---|
| **Diagnóstico do Problema & Impacto (25%)** | [`spec.md`](spec.md) §1 com a dor medida nos dados: decisões sem dono, base real de ~51 atendimentos contra os "80, 90" percebidos, meta irrealista, 56 h de capacidade. [`charter.md`](charter.md) traz beneficiárias e indicadores de impacto com linha de base e meta. |
| **Viabilidade Técnica & Execução (25%)** | **Versão online no GitHub Pages**, que abre direto pelo link, publicada por workflow que roda os testes antes. Protótipo completo sem dependências (`python -m app.web`). **36 testes de aceite** executados ([`evidencias/testes_unittest.txt`](evidencias/testes_unittest.txt)). As 3 cenas da demo foram verificadas no navegador. Plano de migração para o Firebase. |
| **Arquitetura de Negócios & Custos (20%)** | README §7: arquitetura no Firebase. [`custos-e-sustentabilidade.md`](custos-e-sustentabilidade.md): custo mensal estimado por item, quem paga e modelo de sustentabilidade. |
| **Implementação & Gestão de Mudanças (15%)** | [`gestao-de-mudancas.md`](gestao-de-mudancas.md): piloto de 4 semanas, treinamento por áudio, papéis, resistências e mitigação, indicadores de adoção. Roteiro técnico no README §7.7. |
| **Pitch de Defesa & Articulação (15%, só Fase 2)** | Roteiro das 3 cenas no README §4. A apresentação em PDF/PPT é opcional. |
