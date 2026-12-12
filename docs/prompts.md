# Histórico de prompts (programação orientada a IA)

> Registro **verdadeiro** dos pedidos feitos ao agente, do que ele fez e das evidências.
> **Ferramenta:** Claude Code (Anthropic), em uma sessão única em 12/12/2026, conduzida por Gabriel Mathne (stakeholder e representante da equipe).
> Os pedidos estão resumidos e levemente editados para leitura, sem mudar o sentido.

| # | Pedido da equipe | O que o agente fez | Evidência |
|---|---|---|---|
| 1 | "Leia todos os dados e informações que estão na pasta." | Extraiu o zip do Desafio 1 e leu os 8 CSVs, o README e o Excel (8 abas). Resumiu o cenário e apontou que a base real (~51 atendimentos/mês) não bate com a percepção da gestora (80 a 90). | Resumo na conversa |
| 2 | Analisar o passo a passo e as necessidades do hackathon. Preferência por Claude Code, Codex, Anthropic e OpenAI no lugar do IBM Bob. | Leu os 4 PDFs (guia, desafios, webinar SDD, apresentação da ONG). Mapeou os entregáveis obrigatórios (`docs/spec.md`, `prompts.md`, `charter.md`, MIT/CC BY 4.0, só dados sintéticos, prazo 15h). Apontou a divergência entre a apresentação (crianças no espectro autista e famílias) e os dados sintéticos (mulheres em vulnerabilidade). | `PLANO_HACKATHON.md` (fora do repositório) |
| 3 | "Não crie nada, quero conversar; trate-me como stakeholder." | Levantou requisitos com perguntas sobre objetivo, equipe, uso da IBM e usuária principal. | Conversa |
| 4 | Foco nas mães de filhos neurodivergentes, usando só os dados da pasta. Única exceção: Claude Code e Codex no lugar do IBM Bob. | Registrou as decisões e propôs um posicionamento que une as duas fontes, marcando o que é hipótese. | Conversa |
| 5 | A equipe tem 4 pessoas. Separar o projeto em Gestão (Gabriéis) e Design (Pedro e Felipe). | Gerou dois briefings independentes. | `BRIEFING_GESTAO.md`, `BRIEFING_DESIGN.md` (fora do repositório) |
| 6 | Montar tudo aqui. Documento separado sobre mães de filhos neurodivergentes, com palestras e linguagem respeitosa. | Fez perguntas sobre os temas, quem conduz as palestras, o formato e o papel do sistema. Propôs que o sistema nunca dê orientação clínica. | Conversa |
| 7 | **Redefinição:** o impacto principal é gestão, controle, rastreabilidade, financeiro, metas e transparência para doadores. **WhatsApp como coração**, sem login e sem app. | Reestruturou a proposta em torno do WhatsApp por público e apontou que não havia dados financeiros na pasta. | Conversa |
| 8 | Tudo sintético, WhatsApp simulado (solução real no README), áudio vira ata com alertas, site com WhatsApp + admin + "quero ajudar" + transparência, dúvidas vão para a ata. **Sem chaves de API.** | Definiu a IA da demo como simulada e offline, com regras determinísticas, e a stack sem dependências. | Conversa |
| 9 | Stack mais adequada, documentar que foi feito por IA. Admin por clique. Verificação facial em 2 etapas? (pediu prós e contras) | Analisou a verificação facial. Prós: sem senha, difícil de compartilhar, gesto familiar. Contras: biometria é dado sensível pela LGPD, custo, exclusão de celulares simples, ponto único de falha, impossível de demonstrar com honestidade. Recomendou duas etapas pelo telefone + segunda administradora. | Conversa |
| 10 | "Vamos manter da maneira que gere menos custo, duas etapas com o número de telefone. Vamos começar!" | **Construção:** (a) gerador determinístico de dados sintéticos; (b) núcleo de regras (`dados`, `indicadores`, `financeiro`, `riscos`, `atas`); (c) bot do WhatsApp simulado com 4 perfis; (d) site com 5 áreas; (e) 28 testes Dado/Quando/Então; (f) documentação. | Commits do repositório; `docs/evidencias/testes_unittest.txt` (28 testes OK) |
| 11 | "As informações estão muito carregadas; precisamos de dados mais segregados e visão mais limpa, ainda mais para a gestora." | Separou o painel da gestora em abas (Hoje, Alertas, Equipe, Dinheiro, Metas, Reuniões) e a transparência em abas (Resumo, Projetos, Metas, Atendimentos). A aba "Hoje" mostra 4 números e só 3 alertas. Os alertas foram agrupados por gravidade e o histórico ficou recolhido. Acrescentou os testes CA-29 e CA-30. | 30 testes OK; telas conferidas no navegador |
| 12 | "Onde está a simulação do WhatsApp?" | Mostrou a tela `/whatsapp` no navegador e explicou os perfis, os atalhos e o roteiro do pitch. | Conversa |
| 13 | Usar o **Firebase** na versão real, pelo baixo custo, pelas integrações diretas do Google e pela escalabilidade. | Reescreveu a seção "Aplicação real" do README: mapa protótipo → Firebase, WhatsApp por webhook em Cloud Functions, Claude via Functions com Secret Manager, login por telefone no Firebase Auth, Security Rules e App Check, custos do plano Blaze e roteiro de implantação. Ajustou spec e charter. | README, seção 7 |
| 14 | Melhorar o visual ("feio e difícil de entender") e verificar a conformidade com o edital (regras, critérios, requisitos do Desafio 01). | A verificação mostrou que faltava o item 1 do desafio. O agente implementou o **planejamento guiado** (5 perguntas → matriz missão, visão, objetivos e metas → 5W2H → tarefas), as abas Planejamento e Atendimentos, e redesenhou o cabeçalho, a página inicial e o WhatsApp no formato de app. Escreveu `conformidade.md`, `custos-e-sustentabilidade.md` e `gestao-de-mudancas.md`. | 35 testes OK; telas conferidas no navegador |
| 15 | "Como vou apresentar? O ideal seria a aplicação abrir pelo Git, sem trabalho para os avaliadores." | Criou o gerador da versão online estática (`scripts/gerar_site_estatico.py`): 20 páginas renderizadas pelo próprio código e WhatsApp como demonstração guiada, com respostas gravadas do bot real. Criou o workflow do GitHub Pages (testes + publicação) e o teste CA-35. | 35 testes OK; demonstração guiada testada no navegador |
| 16 | "Aplique tudo e faça a criação de tudo." | Com a equipe logada no GitHub (o login foi feito pela pessoa), o agente criou o repositório público, enviou os commits, ativou o GitHub Pages (Source: GitHub Actions) e conferiu o site no ar. O primeiro deploy falhou porque o Pages ainda não estava ativo; os testes passaram, e o deploy funcionou ao rodar de novo. | Workflow "Testes e site online" verde; https://gabrielmathne.github.io/juntas-somos-mais-fortes/ |

## Decisões que o agente **não** tomou sozinho
- Uso de dados financeiros sintéticos criados pela equipe: autorizado no pedido 8.
- Troca do IBM Bob por Claude Code e Codex: decisão da equipe no pedido 4.
- Firebase como plataforma da versão real: decisão da equipe no pedido 13.
- Recuperação de acesso por telefone em vez de biometria facial: decisão da equipe no pedido 10, após a análise de prós e contras.
- As metas SMART são **rascunho para aprovação da ONG**. A IA sugere e a ONG decide.

## Verificação
- `python -m unittest -v` → **35 testes, OK**. A saída completa está em `docs/evidencias/testes_unittest.txt`.
- O site foi aberto no navegador e as 3 cenas da demo foram executadas (ver README, seção 4).
