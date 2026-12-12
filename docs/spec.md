# Especificação: Juntas Somos Mais Fortes · gestão pelo WhatsApp

> Spec autocontida, no formato SDD: problema → requisitos → regras → invariantes → critérios de aceite.
> **Todos os dados citados são sintéticos.** Data de referência do cenário: **12/12/2026** ("hoje").

## 1. Problema
A ONG *Juntas Somos Mais Fortes* (perfil sintético, Recife/PE) apoia mulheres e mães em situação de vulnerabilidade, muitas delas chefes de família, com oficinas, roda de conversa e feira solidária. A apresentação da ONG cita ainda o apoio a famílias de crianças no espectro autista e a frente "Educação e Inclusão". A ONG **não tem planejamento estruturado**. Os dados mostram:
- **Decisões sem dono:** atas com "ninguém ficou responsável", "sem prazo", "Barracas: quem?".
- **Iniciativas paradas ou atrasadas:** lista de voluntárias reserva parada, cartaz da feira atrasado, relatório para apoiadores não iniciado.
- **Metas vagas:** 9 de 10 metas não são mensuráveis. A meta M08 pede 150 atendimentos por mês contra uma base de ~51.
- **Capacidade frágil:** 15 voluntárias ativas somam 56 h/semana. Oficinas já foram canceladas por falta de voluntária.
- **Sem transparência financeira:** não há como mostrar ao doador onde o dinheiro foi aplicado (meta M05, iniciativa I04).
- **Canal preferido:** "Áudio no WhatsApp. Ninguém aqui lê documento grande."

**Decisão que precisa ficar mais fácil:** *o que fazer esta semana, com quem, com qual dinheiro, e o que está em risco.*

## 2. Usuárias
| Usuária | Canal | Objetivo |
|---|---|---|
| Coordenadora geral | WhatsApp + painel administrativo | Transformar reunião em tarefas, ver riscos, controlar o dinheiro |
| Voluntária | WhatsApp | Saber suas tarefas e avisar ausência |
| Mãe atendida | WhatsApp + página de acessibilidade | Tirar dúvidas e ser convidada para atividades |
| Doador(a) e público | WhatsApp + página de transparência | Ver onde cada real foi aplicado |

## 3. Requisitos funcionais
- **RF-01** Transformar a transcrição de um áudio de reunião em ata com **tarefa, responsável e prazo**.
- **RF-02** Gerar **alertas de risco com sugestão de ação** a partir de atas, iniciativas, equipe, plano semanal, finanças, atendimentos e metas.
- **RF-03** Calcular a **capacidade semanal** da equipe e a **ocupação** do plano semanal.
- **RF-04** Registrar **gastos e entradas por mensagem** no WhatsApp, classificando o projeto e a categoria.
- **RF-05** Mostrar a **transparência** pública: totais, cada R$ 100, custo por pessoa, orçamento por projeto, origem das entradas, categorias de gasto, metas e atendimentos.
- **RF-06** Registrar **dúvidas das mães** de forma anônima e incluí-las na **pauta da próxima reunião**.
- **RF-07** Avisar a coordenadora sobre **ausência de voluntária**, sugerindo substituta.
- **RF-08** Receber pelo site o **contato de quem quer ajudar**, mostrando as formas que vão além do dinheiro (oficinas, palestras, divulgação, materiais, espaço, trabalho profissional, doação), e alertar a coordenadora no WhatsApp.
- **RF-09** Exibir uma **página de acessibilidade e inclusão** sem pedir laudo ou dado pessoal.
- **RF-10** Exibir **metas SMART** (rascunho para aprovação), derivadas das metas da equipe.
- **RF-13** **Planejamento guiado:** 5 perguntas simples no WhatsApp geram a **matriz de planejamento estratégico** (missão, visão, objetivos e metas), desdobrada em metas SMART, planos de ação **5W2H a partir de template** e tarefas semanais. A coordenadora aprova.
- **RF-14** Publicar uma **versão online** (GitHub Pages) gerada do próprio código, para a banca avaliar sem instalar nada, com o WhatsApp como demonstração guiada.
- **RF-12** Separar o painel da gestora e a transparência em **abas por assunto**, com uma visão inicial "Hoje" que mostra só o essencial.
- **RF-11** Oferecer acesso administrativo **de demonstração** (um clique) e documentar a recuperação real em duas etapas pelo telefone.

## 4. Regras de negócio
- **RN-01** `capacidade_semanal = Σ horas_semana_disponiveis` das voluntárias com `ativa = sim`. Hora vazia conta 0 e gera o alerta "Horas não informadas".
- **RN-02** `linha_base(programa) = média dos meses com registro`. Mês vazio não entra na média e gera o alerta "Dado não registrado".
- **RN-03** Encaminhamento ou tarefa **sem responsável** gera alerta **alto**.
- **RN-04** Prazo anterior a hoje, em item não concluído, gera alerta **alto** com os dias de atraso.
- **RN-05** `custo_por_pessoa = gasto do projeto no ano ÷ pessoas atendidas registradas`.
- **RN-06** `cada_100_reais(projeto) = 100 × gasto do projeto ÷ gasto total`. A soma é 100.
- **RN-07** A ocupação do plano semanal acima de **80%** da capacidade gera o alerta "Equipe no limite". Horas atribuídas acima das horas disponíveis de uma pessoa geram "Sobrecarga".
- **RN-08** Responsável **inativa** ou **não cadastrada** gera alerta.
- **RN-09** Meta de atendimento **maior que 2× a linha de base** gera o alerta "Meta irrealista", com sugestão de ~1,5× a base. **A decisão é da ONG.**
- **RN-10** Gasto do projeto **≥ 90%** do orçamento gera atenção, e **> 100%** gera estouro (alerta alto).
- **RN-11** Habilidade com **uma única voluntária ativa** gera o alerta "Só uma pessoa sabe".
- **RN-12** A substituta sugerida precisa ser ativa, ter **habilidade em comum** e **horas livres > 0**. A ordem é por horas livres.

## 5. Invariantes
- **INV-01** Os dados de origem (CSVs) **nunca são alterados** pelo sistema. Novos registros ficam em memória no protótipo.
- **INV-02** **Números nunca vêm da IA.** Todo valor exibido é calculado por regra testada.
- **INV-03** Todo alerta tem **sugestão de ação**.
- **INV-04** O painel público **não exibe** dúvidas, nomes de mães nem de crianças.
- **INV-05** A página de acessibilidade **não tem campos** de coleta de dados.
- **INV-06** Nenhuma chave, credencial ou dado real está no repositório.

## 6. Escopo
**Entra hoje:** site com 5 áreas + WhatsApp simulado com 4 perfis + 3 cenas de demo + alertas + transparência + testes.
**Plataforma da versão real:** Firebase (Firestore, Cloud Functions, Cloud Storage, Hosting, Authentication por telefone, Secret Manager). As regras e os critérios de aceite desta spec são o contrato a ser mantido na migração.

**Não entra hoje (roadmap):**
- WhatsApp real (Cloud API);
- transcrição e LLM reais;
- banco de dados persistente;
- login real com 2 etapas;
- envio agendado de relatórios;
- aprovação formal de metas pela ONG dentro do sistema.

**Hipóteses (dados criados pela equipe, sintéticos):** financeiro 2026, orçamento por projeto, palestras de inclusão, dúvidas das mães, plano semanal, metas SMART e transcrições de áudio. Ver `dados/LEIAME.md`.

## 7. Critérios de aceite (Dado / Quando / Então)
Cada critério tem um teste com o mesmo número em `tests/test_sistema.py`.

| CA | Dado | Quando | Então | Regra |
|---|---|---|---|---|
| 01 | 15 voluntárias ativas, Helena sem horas | calculo a capacidade | 56 h | RN-01 |
| 02 | Roda de conversa sem registro em abril | calculo a linha de base | média de 11 meses = 21,6; oficinas = 29,2 | RN-02 |
| 03 | Helena ativa sem horas | avalio riscos da equipe | alerta "Horas não informadas" | RN-01 |
| 04 | Natália com 6 h e 8 h de tarefas | avalio o plano semanal | alerta "Sobrecarga" | RN-07 |
| 05 | Bianca precisa de substituta | busco substitutas | só ativas, com horas livres, sem ela mesma | RN-12 |
| 06 | Cartaz com prazo 2026-11-25, "Atrasada" | avalio em 2026-12-12 | alerta alto, "17 dias de atraso", Bianca | RN-04 |
| 07 | Campanha de tecidos concluída | avalio iniciativas | nenhum alerta para ela | RN-04 |
| 08 | Atas de 26/08, 21/10 e 02/12 sem dono | avalio atas | alerta "Encaminhamento solto" para cada uma | RN-03 |
| 09 | Meta "Atender 150 mulheres por mês" e base ~51 | avalio metas | alerta "Meta irrealista" | RN-09 |
| 10 | Todos os alertas | listo | ordenados por gravidade e todos com sugestão | INV-03 |
| 11 | Lançamentos de 2026 | calculo cada R$ 100 | soma = 100 | RN-06 |
| 12 | Feira com R$ 5.750 e 60 pessoas | calculo o custo por pessoa | R$ 95,83 | RN-05 |
| 13 | Lançamentos | calculo totais | saldo = entradas − saídas | — |
| 14 | 1234,5 | formato em reais | "R$ 1.234,50" | — |
| 15 | Áudio de 09/12 | extraio a ata | Elaine responde pelo relatório até 20/12; barracas sem responsável | RF-01 |
| 16 | Ata do áudio de 09/12 | verifico | alertas: barracas sem dono, prazo do cartaz vencido, Carla inativa | RN-03/04/08 |
| 17 | Áudio cita "400 reais em tecido" | extraio | gasto citado = 400 | RF-01 |
| 18 | Áudio processado | comparo as atas de origem | origem intacta; 1 ata nova em memória | INV-01 |
| 19 | Feira com R$ 5.750 de R$ 6.000 | coordenadora envia "gastei 350 em barraca pra feira" | gasto registrado + alerta "Orçamento estourado" | RN-10 |
| 20 | Mãe envia dúvida sobre barulho no mercado | o bot recebe | dúvida com tema "sobrecarga sensorial" na pauta + aviso à coordenadora | RF-06 |
| 21 | Bianca escreve "não vou poder" | o bot recebe | coordenadora é avisada, com substituta sugerida | RF-07 |
| 22 | Ata com barracas sem dono | coordenadora responde "barracas: Gabriela" | tarefa atribuída a Gabriela Melo | RF-01 |
| 23 | Ata com barracas sem dono | coordenadora responde "barracas: Carla" (inativa) | recusa e pede outra pessoa | RN-08 |
| 24 | Doador | envia "relatório" | recebe "De cada R$ 100…" | RF-05 |
| 25 | Site | abro todas as páginas | todas renderizam e avisam que os dados são sintéticos | RF-05/09 |
| 26 | Formulário "Quero ajudar" | envio como voluntária | a coordenadora recebe alerta no WhatsApp | RF-08 |
| 27 | Página de acessibilidade | abro | diz que não pedimos laudo e não tem campos | INV-05 |
| 28 | Dúvidas registradas | abro a transparência | nenhuma dúvida aparece | INV-04 |
| 29 | Painel da gestora e transparência em abas | abro cada aba | todas renderizam | RF-05/11 |
| 30 | 18 alertas | a gestora abre a aba "Hoje" | vê só os 3 urgentes mais importantes | simplicidade |
| 31 | Respostas da entrevista | gero a matriz | missão "Existimos para que nenhuma mulher…", visão com "o dobro de mulheres", 1º objetivo = oficinas ("oficinas primeiro"), todos com meta SMART | RF-13 |
| 32 | Objetivo "oficinas" | desdobro | ≥ 1 ação 5W2H (com quem e quando) e ≥ 1 tarefa da semana | RF-13 |
| 33 | Coordenadora escreve "planejar" | responde 5 perguntas (estima 30 h) | recebe a matriz e o aviso de que o cadastro mostra 56 h | RF-13, RN-01 |
| 34 | Matriz em rascunho | coordenadora responde "aprovar" | status = aprovado | RF-13 |
| 35 | Gerador da versão online | gero o site estático | todas as páginas existem e nenhum link aponta para o servidor | RF-14 |
| 36 | Página Quero ajudar | abro a página | vejo formas de ajudar além do dinheiro e o aviso à coordenadora diz a forma e o tempo | RF-08 |

## 8. Decisões da equipe (stakeholder)
1. O WhatsApp é o coração: sem app e sem login para mães e voluntárias.
2. O impacto principal é gestão, controle, rastreabilidade, financeiro, metas e objetivos. O apoio às mães de filhos neurodivergentes é impacto complementar.
3. WhatsApp **simulado** na demo, com a solução real documentada no README.
4. 100% dos dados sintéticos, sem chaves de API.
5. Acesso administrativo por clique na demo. Na versão real, duas etapas pelo telefone, pelo menor custo.
6. As dúvidas das mães vão para a pauta da reunião.
7. A versão real será construída no Firebase, pelo baixo custo, pelas integrações diretas do Google e pela escalabilidade.
8. Linguagem respeitosa: "pessoa no espectro autista", "criança neurodivergente", "criança com TEA".
