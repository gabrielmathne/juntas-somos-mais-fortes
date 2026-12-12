# Arquitetura de negócios, custos e sustentabilidade

> **Estimativas para planejamento.** Os valores são aproximados, em reais, para o volume de uma ONG deste porte. Precisam ser conferidos nas tabelas vigentes de cada fornecedor antes da implantação. Nenhum valor aqui vem de contrato real.

## 1. Proposta de valor
| Para quem | Valor entregue |
|---|---|
| Coordenação | Reunião vira tarefa com dono e prazo; alertas antes do problema; plano anual em 5 perguntas; menos tempo com planilha |
| Voluntárias | Sabem o que fazer e quando, pelo WhatsApp. Avisar ausência é simples |
| Mães atendidas | Canal acolhedor para dúvidas, que viram palestras; convites para as atividades |
| Doadores | Veem onde cada real foi aplicado e quanto custa atender cada pessoa, o que gera mais confiança e doações recorrentes |

## 2. Volume considerado (por mês)
- ~400 mensagens recebidas no WhatsApp (coordenação, 15 voluntárias, mães e doadores);
- ~60 mensagens ativas (alertas, lembretes, relatório mensal);
- ~8 áudios de reunião;
- 2 administradoras fazendo login.

## 3. Custo mensal estimado (versão real no Firebase)
| Item | Serviço | Estimativa/mês | Observação |
|---|---|---|---|
| Banco, funções, hospedagem e armazenamento | Firebase (plano Blaze: Firestore, Cloud Functions, Hosting, Storage) | **R$ 0 a R$ 30** | Tende a ficar dentro das cotas gratuitas mensais |
| Login das administradoras | Firebase Authentication por telefone (SMS) | **R$ 0 a R$ 10** | Poucas verificações por mês |
| WhatsApp | WhatsApp Business Platform (Cloud API) | **R$ 30 a R$ 120** | Respostas a quem escreve, na janela de 24 h, custam menos. Alertas e relatórios usam modelos aprovados, cobrados por conversa |
| IA | API do Claude (interpretação e redação) + transcrição de áudio | **R$ 20 a R$ 60** | Prompts curtos, poucas chamadas |
| Domínio | Registro .org.br | **~R$ 4** | ~R$ 40 por ano |
| **Total** | | **≈ R$ 55 a R$ 225/mês** | Cabe na linha "Administrativo" do orçamento (R$ 400/mês) |

**Custo do protótipo atual:** R$ 0. Roda em qualquer computador com Python.

## 4. Quanto isso representa
- Com os dados sintéticos de 2026, a ONG aplicou **R$ 19.750** no ano (~R$ 1.650/mês). O sistema custaria de **3% a 14%** disso.
- **Retorno esperado:**
  - menos oficinas canceladas (base de 96% realizadas, meta de 100%);
  - nenhum gasto acima do orçamento sem aviso;
  - relatório mensal para doadores sem trabalho manual, o que favorece a doação recorrente (meta S5).

## 5. Quem paga: modelo de sustentabilidade
1. **Linha "Administrativo" do orçamento**, que já existe (R$ 4.800/ano no cenário sintético). O sistema cabe nela.
2. **Programas de tecnologia para ONGs:** buscar créditos e descontos de nuvem e de software para organizações sem fins lucrativos, com elegibilidade a confirmar com cada fornecedor.
3. **Apadrinhamento tecnológico:** uma empresa parceira assume o custo mensal em troca de reconhecimento na página de transparência.
4. **Escala:** o mesmo projeto Firebase pode atender várias ONGs, com dados separados por organização, dividindo o custo fixo.

## 6. Riscos de custo e controle
| Risco | Controle |
|---|---|
| Aumento de mensagens ativas | Enviar só alertas urgentes e 1 relatório por mês; o resto, sob demanda |
| Uso inesperado de IA | Limite de chamadas por dia nas funções; regras determinísticas sem IA |
| Surpresa na fatura | Alertas de orçamento no Google Cloud (ex.: aviso em R$ 100 e R$ 200) |
