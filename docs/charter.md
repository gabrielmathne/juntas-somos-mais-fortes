# Charter do projeto: Juntas Somos Mais Fortes · gestão pelo WhatsApp

| | |
|---|---|
| **Problema** | A ONG tem propósito e engajamento, mas as decisões das reuniões não viram tarefas com dono e prazo. As metas estão soltas, a capacidade das voluntárias é desconhecida e não há transparência sobre onde o dinheiro é aplicado. |
| **Beneficiárias** | **Diretas:** a coordenação (2 pessoas que "seguram tudo") e as 15 voluntárias ativas. **Finais:** as mulheres e mães atendidas, muitas chefes de família, e suas famílias, incluindo famílias de crianças neurodivergentes. **Também:** doadores e a comunidade, pela transparência. |
| **Solução** | Um sistema de gestão em que o **WhatsApp é a interface**: o áudio da reunião vira ata com responsáveis, prazos e alertas; gastos são lançados por mensagem; dúvidas das mães vão para a pauta; e um site mostra transparência, acessibilidade e o painel da coordenadora. |
| **Stakeholders** | Coordenação da ONG (patrocinadora e usuária), voluntárias, mães atendidas, doadores e apoiadores, equipe do hackathon, banca avaliadora. |
| **Escopo do protótipo** | **Entra:** site com 5 áreas, WhatsApp simulado com 4 perfis, alertas com sugestão, transparência financeira, metas SMART, 28 testes de aceite. **Não entra:** WhatsApp real, IA real, banco de dados, login real (ver roadmap no README). |
| **Indicadores de sucesso** | % de encaminhamentos com responsável e prazo (meta: 100%) · oficinas realizadas sem cancelamento (base 96%, meta 100%) · relatórios mensais enviados a apoiadores (meta: 12/ano) · tempo para a coordenadora gerar uma ata (de "nunca" para menos de 2 min) · atendimentos por mês (base ~51, meta 75). |
| **Viabilidade e custo para a ONG** | **Muito baixo.** O protótipo roda só com Python, sem dependências. Na versão real, os custos são hospedagem gratuita ou barata, conversas de WhatsApp Business por uso e IA em poucos dólares por mês. Nenhum aplicativo para as usuárias instalarem. |
| **Riscos do projeto** | (1) Baixa adoção. Mitigação: usar o canal que elas já usam e o áudio. (2) Custo das mensagens de WhatsApp. Mitigação: mensagens ativas só para alertas e relatórios. (3) Privacidade (LGPD). Mitigação: dúvidas anônimas, só agregados no painel público, sem laudos. (4) Dependência da coordenadora. Mitigação: segunda administradora e recuperação em 2 etapas. (5) IA interpretando errado. Mitigação: a coordenadora confirma a ata e os números vêm de regras testadas. |
| **Premissas** | Todos os dados são sintéticos. O cenário tem data de 12/12/2026. O tema das mães de filhos neurodivergentes vem da apresentação da ONG e é tratado como impacto complementar. |
| **O que ainda falta** | Validar o fluxo com a coordenação real, aprovar as metas SMART com a ONG, ligar o WhatsApp Business e a IA reais, e adotar persistência em banco. |
| **Equipe** | Gestão: Gabriel Mathne e Gabriel Meireles · Design Thinking e Interação: Pedro Lucas e Felipe Marques. |
