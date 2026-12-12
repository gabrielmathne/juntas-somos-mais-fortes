# Juntas Somos Mais Fortes: gestão pelo WhatsApp

**Hackathon Impacto Social, IA & Gestão de Projetos · Edição Piloto 2026 · Desafio 1 "Da intenção ao plano"**

> **Todos os dados deste repositório são SINTÉTICOS (fictícios).** Não há nenhuma informação real da ONG, nenhuma chave de API, nenhum valor financeiro real e nenhum dado pessoal real. Os dados servem para demonstrar o que o sistema deve fazer e vai fazer.
>
> **Projeto construído com programação orientada a IA.** Todo o código, os dados sintéticos complementares, os testes e a documentação foram gerados pelo **Claude Code** (Anthropic), conduzido pela equipe com o método **SDD (desenvolvimento orientado por especificação)**. O histórico real está em [`docs/prompts.md`](docs/prompts.md).

## Ver o protótipo agora (sem instalar nada)
- **Online:** **https://gabrielmathne.github.io/juntas-somos-mais-fortes/**. O site é publicado automaticamente pelo GitHub Pages a cada push, depois que os **36 testes de aceite** passam ([`.github/workflows/pages.yml`](.github/workflows/pages.yml)).
- **Sem internet:** baixe o repositório e abra [`site/index.html`](site/index.html) no navegador.
- **Por onde começar:** [WhatsApp da coordenadora](site/whatsapp-coordenadora.html) → toque no botão verde para seguir a demonstração guiada. Depois veja o [painel da gestora](site/gestao-hoje.html) e a [transparência](site/transparencia.html).

> Na versão online, o WhatsApp é uma **demonstração guiada**: as respostas foram geradas pelo bot real do sistema e são reproduzidas passo a passo. Para conversar livremente, rode a versão completa (seção 3).

---

## 1. O problema em uma frase
A ONG tem muito propósito e engajamento, mas **as decisões se perdem entre reuniões, cadernos e WhatsApp**. Ninguém sabe quem ficou de fazer o quê, as metas estão soltas, a equipe de voluntárias é irregular e **não há como mostrar a quem doa onde cada real foi aplicado**.

> "A gente decide as coisas na reunião e depois ninguém lembra quem ficou de fazer o quê." (coordenadora, entrevista sintética)

## 2. A solução
Um sistema de gestão **simples**, em que o **WhatsApp é a interface**. A versão real será construída no **Firebase** (ver seção 7). Não há aplicativo para instalar nem senha para as mães e voluntárias. A comunidade atendida já usa o WhatsApp, e a coordenadora disse: *"Áudio no WhatsApp, com certeza. Ninguém aqui lê documento grande."*

| Quem | Manda pelo WhatsApp | Recebe pelo WhatsApp |
|---|---|---|
| **Coordenadora** | `planejar` (5 perguntas que geram missão, visão, objetivos e metas), áudio da reunião, gastos e doações em linguagem natural | Ata com responsáveis e prazos, **alertas do que não bate**, resumo da semana, pauta |
| **Voluntárias** | "minhas tarefas", "feito", "não vou poder" | Tarefas da semana e lembretes |
| **Mães** | Dúvidas (anônimas) | Confirmação e convite para palestras. **A dúvida vai para a pauta da reunião** |
| **Doadores** | "relatório" | Para onde foi cada R$ 100 e quanto custa atender cada pessoa |

E um **site** para quem prefere ver tudo de uma vez:
- **Início**, com o botão do WhatsApp em destaque (canal principal).
- **Transparência**, com painéis públicos sem login, simples e autoexplicativos: entradas, saídas, cada R$ 100, custo por pessoa, orçamento por projeto, metas e atendimentos.
- **Quero ajudar**, com um formulário curto e, ao lado, as **7 formas de ajudar que vão além do dinheiro** (oficinas, palestras, divulgação, materiais, espaço ou transporte, trabalho profissional e doação). A coordenadora recebe um alerta no WhatsApp na hora, com a forma de ajuda e o tempo disponível.
- **Acessibilidade e inclusão**, aberta a qualquer pessoa e sem pedir laudo ou dado: como acolher, como apoiar as mães e a agenda das palestras. Ver [`docs/acessibilidade-maes-neurodivergentes.md`](docs/acessibilidade-maes-neurodivergentes.md).
- **Administração**, o painel da coordenadora, separado em abas com um assunto cada: **Hoje** (4 números e só os 3 alertas mais urgentes) · Planejamento (missão, visão, objetivos, metas, 5W2H e tarefas) · Alertas (agrupados por gravidade) · Equipe · Dinheiro · Atendimentos · Metas · Reuniões (pauta, atas por áudio, histórico).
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
Roda os **36 testes de aceite** da spec. A saída registrada está em [`docs/evidencias/testes_unittest.txt`](docs/evidencias/testes_unittest.txt).

```powershell
python scripts/gerar_dados_sinteticos.py
```
Regera os dados sintéticos complementares. A geração é determinística.

```powershell
python scripts/gerar_site_estatico.py
```
Gera a versão online estática em `site/`.

## 4. Roteiro da demo
0. **Planejar conversando.** Vá em *WhatsApp → Coordenadora*, toque em `planejar` e responda às 5 perguntas usando o botão *Responder*, que traz as respostas da entrevista sintética. Sai a **matriz: missão, visão, objetivos e metas**, com o aviso de que as horas estimadas não batem com o cadastro. Responda `aprovar` e veja tudo em *Gestão → Planejamento*: objetivo → meta SMART → plano 5W2H → tarefas da semana.

Depois, as 3 cenas da gestão do dia a dia:
1. **O áudio da reunião vira ata.** Vá em *WhatsApp → Coordenadora* e clique em *Áudio da reunião de 09/12*. O sistema transcreve, lista 5 decisões e **alerta o que não bate**: as barracas estão sem responsável, o prazo do cartaz já venceu e a Carla está inativa. Responda `barracas: Gabriela` e a tarefa é atribuída.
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
  5. **Evidência:** 36 testes Dado/Quando/Então, executados de verdade.
- **Princípio de projeto:** **números nunca vêm da IA.** Capacidade, custo por pessoa, orçamento e alertas são calculados por regras testadas. A IA, na versão real, só transcreve, interpreta e redige, e a ONG decide.
- **Rastreabilidade:** cada critério da spec (`CA-xx`) tem um teste com o mesmo número em `tests/test_sistema.py`.

## 7. Aplicação real: o sistema construído no Firebase
No protótipo, tudo é **simulado e offline** por regra do desafio: sem chaves e sem serviços externos. A **versão real será construída no Firebase** (Google), por três motivos:
- **Custo baixo.** O volume da ONG é pequeno, com poucas dezenas de mensagens, áudios e lançamentos por semana. Os planos do Firebase cobram por uso e têm cotas gratuitas mensais.
- **Integrações diretas do Google.** Banco, funções, login por telefone, armazenamento, hospedagem e monitoramento ficam num só lugar, sem servidor para manter.
- **Escalável.** O mesmo projeto atende uma ONG ou várias, sem reescrever o sistema.

### 7.1 Do protótipo para o Firebase
A lógica testada do protótipo (`app/nucleo/`) é a **especificação executável** da versão real. Cada regra vira uma Cloud Function, mantendo os mesmos critérios de aceite (`CA-xx`).

| Protótipo (hoje) | Versão real no Firebase |
|---|---|
| CSVs em `dados/` | **Cloud Firestore**, com coleções `voluntarias`, `tarefas`, `atas`, `lancamentos`, `orcamentos`, `metas`, `duvidas`, `contatos` e `alertas` |
| `app/nucleo/whatsapp.py` (bot simulado) | **Cloud Functions** com um endpoint HTTPS que recebe o **webhook do WhatsApp** e responde pela API |
| `app/nucleo/riscos.py` (alertas) | **Cloud Functions** disparadas por gatilhos do Firestore (ao gravar uma tarefa, um gasto ou uma ata) e pelo **Cloud Scheduler** (verificação diária de prazos e resumo semanal) |
| `app/nucleo/atas.py` (transcrição sintética) | **Cloud Storage** guarda o áudio recebido, e uma função faz a transcrição e a extração da ata |
| `app/web.py` (site) | **Firebase Hosting** (site público e painel), com HTTPS e domínio próprio |
| Acesso de demonstração por clique | **Firebase Authentication** com **login por telefone** (SMS) |
| Totais calculados ao abrir a página | Totais mantidos por função a cada lançamento, para o painel de transparência carregar rápido |

### 7.2 WhatsApp (solução real)
- **WhatsApp Business Platform (Cloud API da Meta):** um número exclusivo da ONG. As mensagens chegam por **webhook** a uma Cloud Function, que roda a mesma lógica de `app/nucleo/whatsapp.py` e grava tudo no Firestore.
- **Custos:** conversas iniciadas pela pessoa têm janela de atendimento de 24 h. Mensagens ativas, como alertas e relatórios, usam **modelos aprovados** (templates) e são cobradas por conversa.
- **Alternativa:** **Twilio WhatsApp**, citado no guia do hackathon. É mais simples de começar, com custo por mensagem.
- **Opt-in:** cada pessoa autoriza receber mensagens. Há opção de sair a qualquer momento, por exemplo enviando "SAIR".

### 7.3 IA na versão real
- As **Cloud Functions** chamam a API do **Claude** (Anthropic) para extrair a ata em **JSON validado** (tarefa, responsável, prazo), interpretar gastos escritos livremente e redigir os resumos.
- A transcrição usa um modelo de fala para texto, como o da OpenAI, só para os áudios da coordenadora.
- As **regras determinísticas continuam decidindo** os alertas e os números. A IA só interpreta e redige.
- **Chaves de API** ficam no **Secret Manager** do Google Cloud, ligado às funções, **nunca no código** (`.env` está no `.gitignore`).
- **Custo:** com o volume da ONG e prompts curtos, a IA custa poucos dólares por mês.

### 7.4 Acesso administrativo: duas etapas pelo telefone
- **Firebase Authentication com verificação por telefone:** a coordenadora entra com o número cadastrado e recebe um **código de uso único por SMS**. A autenticação multifator (MFA) por SMS pode ser ativada sobre o login.
- **Recuperação em 2 etapas:** código no telefone cadastrado + **confirmação da segunda administradora**, registrada no Firestore por uma função. Assim, ninguém fica trancada fora e ninguém entra sozinha.
- **Permissões:** só usuárias com papel `admin` (custom claims do Firebase Auth) leem os dados internos.
- Foi escolhida por ter **o menor custo** e não exigir guardar biometria, que é dado sensível pela LGPD. A verificação facial foi analisada e descartada.
- **Observação de custo:** o envio de SMS de verificação é cobrado por mensagem, conforme a tabela vigente do Google. O volume é mínimo, porque só as administradoras fazem login.
- No protótipo, o acesso é só um clique: "Entrar como coordenadora (demonstração)".

### 7.5 Segurança e LGPD no Firebase
- **Firestore Security Rules:**
  - o **painel público** lê só a coleção de **totais agregados**;
  - dúvidas, contatos e voluntárias são **visíveis só para administradoras**;
  - mães e voluntárias **não precisam de conta**, porque interagem só pelo WhatsApp.
- **App Check** protege o banco e as funções contra acesso de fora do site oficial.
- **Dados:**
  - as dúvidas das mães são guardadas **sem nome nem telefone**;
  - não pedimos laudo nem diagnóstico;
  - dados de crianças não são coletados;
  - há consentimento no primeiro contato e direito de exclusão;
  - os dados ficam na região do Google Cloud em **São Paulo** (`southamerica-east1`).
- **Backup:** exportação agendada do Firestore.

### 7.6 Custo estimado
- **Plano:** o **Blaze**, pago por uso, é necessário para usar Cloud Functions e chamar APIs externas. Ele mantém as **cotas gratuitas mensais** do Firestore, das Functions e do Hosting. No volume de uma ONG deste porte, o uso tende a ficar **dentro ou perto dessas cotas**.
- **Custos variáveis:** conversas ativas de WhatsApp, SMS de login e chamadas de IA. Todos são pequenos e previsíveis.
- **Controle:** configure **alertas de orçamento** no Google Cloud para evitar surpresas.

### 7.7 Roteiro de implantação
1. Criar o projeto Firebase da ONG (região São Paulo), Firestore, Hosting e Authentication por telefone.
2. Migrar os dados para o Firestore. O formato dos CSVs já serve de modelo para as coleções.
3. Portar `app/nucleo/` para Cloud Functions, rodando os mesmos 36 critérios de aceite.
4. Ligar o número do WhatsApp Business ao webhook e aprovar os modelos de mensagem.
5. Publicar o site no Hosting e fazer o piloto com a coordenação por 4 semanas.

## 8. Estrutura do repositório
```
app/
  nucleo/        regras testáveis: dados, indicadores, financeiro, riscos, atas, planejamento, whatsapp
  static/        logo da ONG
  web.py         site + WhatsApp simulado (servidor da biblioteca padrão)
dados/           CSVs sintéticos do desafio + sintéticos complementares (ver dados/LEIAME.md)
docs/            spec.md · prompts.md · charter.md · conformidade.md · custos-e-sustentabilidade.md
                 gestao-de-mudancas.md · acessibilidade-maes-neurodivergentes.md · evidencias/
scripts/         gerador dos dados sintéticos complementares e da versão online (site/)
site/            versão online estática (GitHub Pages), gerada a partir do código
tests/           36 critérios de aceite (unittest)
```

## 9. Conformidade com o edital
A checagem item a item das regras, dos critérios de avaliação e dos requisitos do Desafio 01 está em [`docs/conformidade.md`](docs/conformidade.md). Custos: [`docs/custos-e-sustentabilidade.md`](docs/custos-e-sustentabilidade.md). Implantação: [`docs/gestao-de-mudancas.md`](docs/gestao-de-mudancas.md).

## 10. Licenças
- **Código:** [MIT](LICENSE).
- **Documentação** (`docs/`, README e textos do site): [CC BY 4.0](docs/LICENCA-DOCUMENTACAO.md).
