# 💜 Juntas Somos Mais Fortes: gestão pelo WhatsApp

**Hackathon Impacto Social, IA & Gestão de Projetos · Edição Piloto 2026 · Desafio 1 "Da intenção ao plano"**

> ⚠️ **Todos os dados deste repositório são SINTÉTICOS (fictícios).** Não há nenhuma informação real da ONG, nenhuma chave de API, nenhum valor financeiro real e nenhum dado pessoal real. Os dados servem para demonstrar o que o sistema deve fazer e vai fazer.
>
> 🤖 **Projeto construído com programação orientada a IA.** Todo o código, os dados sintéticos complementares, os testes e a documentação foram gerados pelo **Claude Code** (Anthropic), conduzido pela equipe com o método **SDD (desenvolvimento orientado por especificação)**. O histórico real está em [`docs/prompts.md`](docs/prompts.md).

---

## 1. O problema em uma frase
A ONG tem muito propósito e engajamento, mas **as decisões se perdem entre reuniões, cadernos e WhatsApp**. Ninguém sabe quem ficou de fazer o quê, as metas estão soltas, a equipe de voluntárias é irregular e **não há como mostrar a quem doa onde cada real foi aplicado**.

> "A gente decide as coisas na reunião e depois ninguém lembra quem ficou de fazer o quê." (coordenadora, entrevista sintética)

## 2. A solução
Um sistema de gestão **simples**, em que o **WhatsApp é a interface**. Não há aplicativo para instalar nem senha para as mães e voluntárias. A comunidade atendida já usa o WhatsApp, e a coordenadora disse: *"Áudio no WhatsApp, com certeza. Ninguém aqui lê documento grande."*

| Quem | Manda pelo WhatsApp | Recebe pelo WhatsApp |
|---|---|---|
| **Coordenadora** | Áudio da reunião, gastos e doações em linguagem natural | Ata com responsáveis e prazos, **alertas do que não bate**, resumo da semana, pauta |
| **Voluntárias** | "minhas tarefas", "feito", "não vou poder" | Tarefas da semana e lembretes |
| **Mães** | Dúvidas (anônimas) | Confirmação e convite para palestras. **A dúvida vai para a pauta da reunião** |
| **Doadores** | "relatório" | Para onde foi cada R$ 100 e quanto custa atender cada pessoa |

E um **site** para quem prefere ver tudo de uma vez:
- **Início**, com o botão do WhatsApp em destaque (canal principal).
- **Transparência**, com painéis públicos sem login, simples e autoexplicativos: entradas, saídas, cada R$ 100, custo por pessoa, orçamento por projeto, metas e atendimentos.
- **Quero ajudar**, com o cadastro de voluntária ou doador. A coordenadora recebe um alerta no WhatsApp na hora.
- **Acessibilidade e inclusão**, aberta a qualquer pessoa e sem pedir laudo ou dado: como acolher, como apoiar as mães e a agenda das palestras. Ver [`docs/acessibilidade-maes-neurodivergentes.md`](docs/acessibilidade-maes-neurodivergentes.md).
- **Administração**, o painel da coordenadora, separado em abas com um assunto cada: **Hoje** (4 números e só os 3 alertas mais urgentes) · Alertas (agrupados por gravidade) · Equipe · Dinheiro · Metas · Reuniões (pauta, atas por áudio, histórico).
- A **Transparência** também é separada em abas: Resumo · Projetos · Metas 2027 · Atendimentos.

## 3. Como rodar (sem instalar nada além do Python)
Requisito: **Python 3.12+**. Não há dependências externas, porque usamos só a biblioteca padrão.

```powershell
python -m app.web
```
Abra **http://localhost:8000**.

```powershell
python -m unittest -v
```
Roda os **30 testes de aceite** da spec. A saída registrada está em [`docs/evidencias/testes_unittest.txt`](docs/evidencias/testes_unittest.txt).

```powershell
python scripts/gerar_dados_sinteticos.py
```
Regera os dados sintéticos complementares. A geração é determinística.

## 4. Roteiro da demo: as 3 cenas
1. **O áudio da reunião vira ata.** Vá em *WhatsApp → Coordenadora* e clique em 🎙️ *Áudio da reunião de 09/12*. O sistema transcreve, lista 5 decisões e **alerta o que não bate**: as barracas estão sem responsável, o prazo do cartaz já venceu e a Carla está inativa. Responda `barracas: Gabriela` e a tarefa é atribuída.
2. **Um gasto aparece no painel.** Envie `gastei 350 em barraca pra feira`. O sistema registra o gasto e avisa que o **orçamento da feira estourou**. Em *Transparência*, o valor já está atualizado.
3. **A dúvida de uma mãe vira pauta.** Em *WhatsApp → Mãe*, envie uma dúvida. A mãe recebe acolhimento e convite para a palestra, a coordenadora recebe um aviso, e a dúvida aparece na **pauta da próxima reunião** em *Administração*.

Extras para a demo:
- *Voluntária → "não vou poder essa semana"*: a coordenadora recebe uma sugestão de substituta com a mesma habilidade e horas livres.
- *Quero ajudar*: o alerta chega no WhatsApp da coordenadora.
- *Doador → "relatório"*: mostra a transparência direto no WhatsApp.

## 5. Equipe e divisão de trabalho
| Frente | Integrantes | Responsabilidade |
|---|---|---|
| **Gestão** | **Gabriel Mathne** e **Gabriel Meireles** | Gestão, métricas e controle: metas SMART, indicadores, capacidade da equipe, catálogo de riscos, financeiro e transparência, charter |
| **Design Thinking e Interação** | **Pedro Lucas** e **Felipe Marques** | Empatia, persona, jornada, roteiro da conversa, telas, mensagens de WhatsApp, simplicidade e pitch |

A divisão foi definida no início e registrada nos briefings de cada frente. A **construção foi centralizada** em uma sessão com o Claude Code, conduzida por Gabriel Mathne como stakeholder e representante da equipe.

## 6. Como foi feito com IA (programação orientada a IA)
- **Ferramentas:** Claude Code (agente de programação da Anthropic), que gerou o código, os testes, os dados sintéticos e os documentos. Codex (OpenAI) foi a ferramenta prevista para revisão cruzada. **IBM Bob e watsonx Orchestrate não foram usados**, por decisão da equipe.
- **Método SDD:**
  1. **Explore:** leitura de todos os documentos e dados.
  2. **Propose:** a equipe tomou as decisões em conversa com o agente, como stakeholder.
  3. **Review:** as regras foram registradas em [`docs/spec.md`](docs/spec.md).
  4. **Apply:** o agente implementou o código seguindo a spec.
  5. **Evidência:** 30 testes Dado/Quando/Então, executados de verdade.
- **Princípio de projeto:** **números nunca vêm da IA.** Capacidade, custo por pessoa, orçamento e alertas são calculados por regras testadas. A IA, na versão real, só transcreve, interpreta e redige, e a ONG decide.
- **Rastreabilidade:** cada critério da spec (`CA-xx`) tem um teste com o mesmo número em `tests/test_sistema.py`.

## 7. Aplicação real: qual seria a melhor forma
No protótipo, tudo é **simulado e offline** por regra do desafio: sem chaves e sem serviços externos. Na versão real, a recomendação de **menor custo** é a seguinte.

### 7.1 WhatsApp (solução real)
- **WhatsApp Business Platform (Cloud API da Meta):** um número exclusivo da ONG. As mensagens chegam por **webhook** ao servidor, que já tem a mesma lógica de `app/nucleo/whatsapp.py`. As conversas iniciadas pelo usuário têm janela de atendimento gratuita de 24 h. Mensagens ativas, como alertas e relatórios, usam **modelos aprovados** (templates) e têm custo por conversa. Organizações sem fins lucrativos podem negociar condições.
- **Alternativa:** **Twilio WhatsApp**, citado no guia do hackathon. É mais simples de começar, com custo por mensagem.
- **Opt-in:** cada pessoa autoriza receber mensagens. Há opção de sair a qualquer momento, por exemplo enviando "SAIR".

### 7.2 IA na versão real
- **Transcrição de áudio:** um modelo de fala para texto, como o da OpenAI, só para os áudios da coordenadora.
- **Interpretação e redação:** a API do **Claude** (Anthropic) extrai a ata em **JSON validado** (tarefa, responsável, prazo), interpreta gastos escritos livremente e redige os resumos. As **regras determinísticas continuam decidindo** os alertas e os números.
- **Custo:** o uso é baixo, com poucas dezenas de áudios e mensagens por semana. Prompts curtos e cache mantêm o custo em poucos dólares por mês.
- **Chaves de API** ficam em um cofre de segredos do provedor de hospedagem, **nunca no código** (`.env` está no `.gitignore`).

### 7.3 Acesso administrativo: duas etapas pelo telefone
- Entrada com senha (ou passkey) + **código de uso único** enviado por SMS ou WhatsApp ao **número cadastrado** da coordenadora.
- **Recuperação de acesso em 2 etapas:** código no telefone cadastrado + **confirmação da segunda administradora**. Assim, ninguém fica trancada fora e ninguém entra sozinha.
- Foi escolhida por ter **o menor custo** e não exigir guardar biometria, que é dado sensível pela LGPD. A verificação facial foi analisada e descartada pelos custos, pelo risco legal e pela exclusão de quem tem celulares simples.
- No protótipo, o acesso é só um clique: "Entrar como coordenadora (demonstração)".

### 7.4 Dados, hospedagem e LGPD
- **Banco:** SQLite ou PostgreSQL gratuito no lugar dos CSVs, com backup diário.
- **Hospedagem:** um serviço com plano gratuito ou barato, com HTTPS.
- **LGPD:**
  - as dúvidas das mães são **guardadas sem nome**;
  - o painel público mostra **só números somados**;
  - não pedimos laudo nem diagnóstico;
  - dados de crianças não são coletados;
  - consentimento no primeiro contato;
  - direito de exclusão.

## 8. Estrutura do repositório
```
app/
  nucleo/        regras testáveis: dados, indicadores, financeiro, riscos, atas, whatsapp
  web.py         site + WhatsApp simulado (servidor da biblioteca padrão)
dados/           CSVs sintéticos do desafio + sintéticos complementares (ver dados/LEIAME.md)
docs/            spec.md · prompts.md · charter.md · acessibilidade-maes-neurodivergentes.md · evidencias/
scripts/         gerador determinístico dos dados sintéticos complementares
tests/           30 critérios de aceite (unittest)
```

## 9. Licenças
- **Código:** [MIT](LICENSE).
- **Documentação** (`docs/`, README e textos do site): [CC BY 4.0](docs/LICENCA-DOCUMENTACAO.md).
