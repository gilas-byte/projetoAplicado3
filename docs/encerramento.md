# Encerramento acadêmico do Radar ENEM

**Data:** 14/12/2026 · **Responsável:** Samuel Silva de Rezende (Product Owner) ·
**Decisão:** [DL-13](decisoes/README.md#dl-13--encerramento-acadêmico-do-projeto-e-desligamento-da-publicação)

O Radar ENEM foi o produto de dados da Equipe KiraSapiens NeuroTech, registrada como
Equipe A no Projeto Aplicado III e como Equipe G em Computação em Nuvem, no Bacharelado em
Ciência de Dados e Inteligência Artificial do UniSENAI/SC (4ª fase, 2026/2). O app mostrava
em que posição a nota de uma pessoa no ENEM fica em relação aos participantes de 2019 a 2022,
no Brasil, na região e na UF, por perfil socioeconômico e pela escolaridade da família, a
partir dos microdados públicos do INEP (7,51 GB e 17.744.217 registros), sem gravar nada do
que o usuário digitava e sem mostrar grupos com menos de 100 participantes.

Com todas as entregas feitas e as avaliações que dependiam do produto no ar já publicadas,
a equipe encerra o projeto em caráter acadêmico: a publicação no Replit foi desligada, o
monitor externo ficou só com disparo manual, e este repositório fica público como registro
e portfólio.

## Equipe

| Integrante | Papel |
| --- | --- |
| Samuel Silva de Rezende | Líder e Product Owner; hospedagem e operação no Replit, monitor, custos e IAM |
| Vinícius Joacir dos Anjos | Líder de Desenvolvimento e IA; camadas de dados, laboratórios, medições e `RUNBOOK.md` |
| Guilherme da Silva Anselmo | QA, validações, integridade e segurança; design e front-end; administração do repositório |

Professor responsável pelo Projeto Aplicado III: Gustavo Stangherlin Cantarelli. Professor
de Computação em Nuvem: Felipe de Sousa Sovernigo. Banca da apresentação final (01/12/2026):
Gustavo Stangherlin Cantarelli, Milena Maredmi Corrêa Teixeira Veiga e Fernanda Tagima.

## Entregas e avaliações

### Projeto Aplicado III

| Atividade | Peso | Entrega | Nota | Onde está |
| --- | --- | --- | --- | --- |
| AV4: problema comparativo individual | 15% | 18/11/2026 | **100** | [`docs/av4/`](av4/); tags `av4-*` |
| AV6: relatório final do produto de dados | 20% | 24/11/2026 | **95** | [`docs/av6/`](av6/) |
| AV7: apresentação final para a banca | 20% | 01/12/2026 | **100** | [`docs/apresentacao/`](apresentacao/) |
| AV5.3: portfólio de divulgação (3ª publicação) | — | 01/12/2026 | aguardando nota em 14/12/2026 | [`docs/av5/`](av5/) |

As demais atividades da unidade curricular (plano de trabalho, AV3 e publicações anteriores)
não têm a nota registrada aqui.

### Computação em Nuvem

| Atividade | Entrega | Nota | Onde está |
| --- | --- | --- | --- |
| Entrega final do trabalho (Av2 e Av3, Portfólio EaD) | 01/12/2026 | **97** | [`Computação-em-Nuvem/entrega-final/`](../Computação-em-Nuvem/entrega-final/) |

## O que os avaliadores destacaram

- **AV7 (banca):** cuidado com acessibilidade, boas análises e gráficos, apresentações bem
  feitas, boa contextualização do problema, informações de governança e segurança e a
  visão de cliente para vender o produto.
- **Computação em Nuvem:** separação clara entre a produção (Replit Reserved VM) e os
  laboratórios de aula; governança no GitHub (ruleset `proteger-main` sem exceções, 2FA e
  rastreabilidade de commits, PRs e revisões); transparência de custos, com prints reais de
  uso e faturamento e contenção ativa; o experimento antes × depois feito no próprio link
  público (−45% no tempo de resposta com `st.cache_resource`); o diagrama único com os seis
  pontos únicos de falha; e a completude do `RUNBOOK.md`.

## Onde perdemos pontos (e a lição de cada um)

| Atividade | Desconto | Lição |
| --- | --- | --- |
| AV6 | O modelo de relatório usado "era apenas para o Planejamento" | Conferir, em cada entrega, qual modelo de documento a atividade pede, e não reaproveitar o da etapa anterior |
| Nuvem | Evidências técnicas só citadas, sem a saída bruta no PDF (gitleaks, restauração da Aula 8, incidente de falta de memória e limpeza local) | Quando a evidência é a saída de um comando, colar o trecho relevante no próprio documento, além de apontar o arquivo do repositório |
| Nuvem | Rollback e failover só descritos, sem execução registrada | Ensaiar o procedimento ao menos uma vez e guardar o registro (horário, comandos, tempo até a volta) |
| Nuvem | Resíduo de senhas de laboratório nos PRs fechados #41 e #42, mesmo detectadas antes do merge | Nunca escrever senha real, nem de laboratório, em arquivo versionado: usar variáveis de ambiente e `.env` fora do Git desde o primeiro commit, e rodar a varredura (`gitleaks` com `gitleaks-radar.toml`) antes de abrir o PR |

Outras lições do projeto, registradas nas decisões e nos relatórios:

- **Medir antes de escalar:** a lentidão do recorte territorial se resolveu com cache, no
  código, e não com uma máquina maior (DL-12).
- **Privacidade orienta a arquitetura:** manter os artefatos fora do Git (R1) decidiu o
  provedor de hospedagem e deu origem ao monitor de exposição.
- **Revisão em par é barreira de segurança:** as senhas do PR #41 foram encontradas na
  revisão, antes do merge, e a proteção da `main` tornou essa revisão obrigatória para todos.

## Situação final dos recursos

| Recurso | Situação em 14/12/2026 |
| --- | --- |
| Publicação no Replit (Reserved VM) | **Cancelada** pelo PO em 14/12/2026 ("Cancelar publicação", que encerra a cobrança da VM); status "Não publicado" ([prints](deploy/evidencias/encerramento-2026-12-14/)) |
| Projeto privado no Replit (código e artefatos) | Guardado, sem publicação |
| Monitor externo (GitHub Actions) | Agendamento removido; só disparo manual |
| Repositório no GitHub | Público, como registro acadêmico e portfólio; sem novas funcionalidades |
| Versões | Última: **v1.0.1** (tags `v1.0-beta`, `v1.0` e `v1.0.1`) |
| Microdados e artefatos | Fora do Git, como sempre (R1); podem ser refeitos com o ETL a partir dos zips do INEP |
| Publicação da AV5.3 no LinkedIn | No ar (<https://lnkd.in/p/dqf49gjF>); republicações dos demais integrantes, se houver, ficam a critério de cada um |

## Custo final da hospedagem

No painel de Uso do Replit, por projeto, em 14/12/2026, depois do cancelamento
([print](deploy/evidencias/encerramento-2026-12-14/03-custo-total-do-projeto.png)):

| Recurso | Custo |
| --- | --- |
| Hospedagem do projeto (Reserved VM) | US$ 12,52 |
| IA (Agent do Replit, configuração da publicação) | US$ 1,53 |
| Tráfego e dados | US$ 0,37 |
| Armazenamento | US$ 0,00 |
| **Total** | **US$ 14,43** |

Os US$ 12,52 de hospedagem correspondem a cerca de 602 horas a US$ 0,0208 por hora, ou seja,
os cerca de 25 dias em que a VM ficou ligada, de 19/11 a 14/12/2026. O custo ficou dentro
dos créditos mensais do plano Core do PO, com a recarga automática desativada; não houve
cobrança além dos créditos.

## Ideias para quem continuar

- **v1.1 (DL-12, item 2):** compactar os artefatos em memória (vetores numéricos só de
  leitura) para tirar a produção do limite de 2 GiB.
- **Compressão dos arquivos estáticos** do front-end, que pesavam cerca de 9 MB na primeira
  visita.
- **Segundo administrador ou conta institucional** no provedor de hospedagem, para não
  depender da conta pessoal do PO (ponto único de falha 3 do relatório de Nuvem).

Para publicar de novo: gerar os artefatos (`README.md`, Pipeline de dados), seguir
[`docs/deploy/replit.md`](deploy/replit.md) e o [`RUNBOOK.md`](../RUNBOOK.md), seções 4 e 10,
e devolver o bloco `schedule` do monitor (`.github/workflows/monitor-producao.yml`).
