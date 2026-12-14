# Encerramento acadêmico do Radar ENEM

**Data:** 14/12/2026 · **Responsável:** Samuel Silva de Rezende (Product Owner) ·
**Decisão:** [DL-13](decisoes/README.md#dl-13--encerramento-acadêmico-do-projeto-e-desligamento-da-publicação)

Este documento fecha formalmente o projeto Radar ENEM em caráter acadêmico. Ele reúne, num
só lugar, o que foi construído, como o trabalho andou, cada entrega com a sua nota e o
feedback dos professores, o que a equipe aprendeu com os descontos, a situação final de
cada recurso e o caminho para quem quiser continuar.

## Sumário

1. [Identificação](#1-identificação)
2. [O produto](#2-o-produto)
3. [Linha do tempo](#3-linha-do-tempo)
4. [Entregas e avaliações](#4-entregas-e-avaliações)
5. [Feedback dos professores, na íntegra](#5-feedback-dos-professores-na-íntegra)
6. [Onde perdemos pontos e o que aprendemos](#6-onde-perdemos-pontos-e-o-que-aprendemos)
7. [O projeto em números](#7-o-projeto-em-números)
8. [Arquitetura final em produção](#8-arquitetura-final-em-produção)
9. [Desligamento da publicação e custo final](#9-desligamento-da-publicação-e-custo-final)
10. [Situação final dos recursos](#10-situação-final-dos-recursos)
11. [O que ficou de fora](#11-o-que-ficou-de-fora)
12. [Como reativar ou continuar](#12-como-reativar-ou-continuar)
13. [Mapa dos documentos](#13-mapa-dos-documentos)
14. [Agradecimentos](#14-agradecimentos)

---

## 1. Identificação

| Item | Detalhe |
| --- | --- |
| Instituição | Centro Universitário SENAI Santa Catarina (UniSENAI/SC), Campus Florianópolis |
| Curso | Bacharelado em Ciência de Dados e Inteligência Artificial, 4ª fase, 2026/2 |
| Unidades curriculares | Projeto Aplicado III (turma 444311) e Computação em Nuvem (444313) |
| Equipe | **KiraSapiens NeuroTech**: Equipe A no Projeto Aplicado III e Equipe G (Grupo G) em Computação em Nuvem |
| Período | 11/08/2026 (primeiro commit) a 14/12/2026 (encerramento) |
| Repositório | <https://github.com/gilas-byte/projetoAplicado3> |
| Aplicação | <https://radarenem-projetoaplicado3-kirasapiens.replit.app> (no ar de 19/11 a 14/12/2026) |

| Integrante | Papel | Camadas principais |
| --- | --- | --- |
| Samuel Silva de Rezende | Líder e Product Owner | Módulo Equidade socioeconômica; hospedagem e operação no Replit; monitor externo; custos; IAM; documentação das entregas |
| Vinícius Joacir dos Anjos | Líder de Desenvolvimento e IA | Módulo Recorte territorial; camadas de dados; laboratórios de Nuvem; medições de desempenho; `RUNBOOK.md`; principal revisor de PRs |
| Guilherme da Silva Anselmo | QA, validações, integridade e segurança; design e front-end | Módulo Capital escolar familiar; front-end e servidor de estáticos; administração do repositório (dono) |

| Papel | Pessoa |
| --- | --- |
| Professor responsável pelo Projeto Aplicado III (líder técnico e orientador) | Gustavo Stangherlin Cantarelli |
| Professor de Computação em Nuvem | Felipe de Sousa Sovernigo |
| Coorientadores | Hugo Menezes Barra, Fernando Ramos Lengler, Cláudio Rapôso, Felipe Sovernigo e Marco Aurélio Silva Areas |
| Banca da apresentação final (01/12/2026) | Gustavo Stangherlin Cantarelli, Milena Maredmi Corrêa Teixeira Veiga e Fernanda Tagima (FIESC) |

## 2. O produto

**Problema.** O INEP divulga a nota de cada participante do ENEM e publica os microdados de
todos, mas só como arquivos brutos. Quem recebe uma nota (por exemplo, 650 em Matemática)
não sabe quantos participantes ficaram abaixo dela, nem como ela se compara com quem teve o
mesmo ponto de partida (renda, estado, escolaridade dos pais). Os microdados são públicos,
mas só quem programa consegue lê-los.

**Solução.** O Radar ENEM é um produto de dados de livre acesso. A pessoa digita a sua nota
e vê em que posição ela fica em relação aos participantes das edições de 2019 a 2022, em
quatro módulos:

| Módulo | Pergunta que responde | Autor |
| --- | --- | --- |
| Início | Em que posição a minha nota fica entre todos os participantes? | Base comum (motor v1) |
| Equidade socioeconômica | E entre quem tem o mesmo perfil socioeconômico? | Samuel |
| Recorte territorial | E na minha UF, na minha região e no Brasil? | Vinícius |
| Capital escolar familiar | E entre quem tem a mesma escolaridade da família? | Guilherme |

**Regras que valeram do começo ao fim:**

- **R1:** os microdados e os artefatos derivados nunca entram no Git.
- **R3:** a distribuição exata (`dist_exata`) nunca sai do backend (ADR-001).
- **R6:** nada do que o usuário digita é gravado; o app não tem login nem banco.
- **Piso de 100:** nenhum grupo com menos de 100 participantes é exibido.

**Dados.** Microdados do ENEM de 2019, 2020, 2021 e 2022 (INEP): 2,40 GB compactados,
7,51 GB de CSV e 17.744.217 registros, tratados pelo ETL (RAW → TRUSTED → ANALYTICS) e
resumidos em cinco artefatos Parquet agregados (12,6 MB), os únicos que iam para a
hospedagem.

## 3. Linha do tempo

| Data | Marco | Evidência |
| --- | --- | --- |
| 11/08/2026 | Repositório criado no GitHub | Primeiro commit (`f95198e`) |
| Agosto/2026 | Plano de trabalho da equipe (AV1) | `Plano_de_Trabalho_AV1_RadarENEM-Equipe_A.pdf` |
| 25/09/2026 | Benchmark de ferramentas que decidiu a stack de dados | `docs/stack/` |
| 29/09/2026 | Sprint 3: primeiro fluxo ponta a ponta, input → consulta → estatística → visualização (AV2) | `docs/apresentacao/AV2.md` |
| 13/10/2026 | Sprint 4: pipeline de dados completo sobre os microdados reais (AV3) | `docs/relatorio/AV3.md` |
| 13/10/2026 | 2ª publicação de divulgação extensionista (AV5.2) | Portfólio da AV5.2 |
| 02/11/2026 | Motor estatístico v1 e regras do módulo Equidade (DL-01, DL-03); saída de um integrante e redistribuição dos módulos (DL-02) | `docs/decisoes/README.md` |
| 02 a 10/11/2026 | Os três capítulos autorais da AV4, um por integrante | Tags `av4-equidade-samuel`, `av4-territorial-vinicius`, `av4-capital-gilas` |
| 16/11/2026 | Replit escolhido como hospedagem definitiva (DL-08) | `docs/decisoes/README.md` |
| 18/11/2026 | Relatório consolidado da AV4 enviado no AVA | `docs/av4/` |
| 19/11/2026 | **Radar ENEM no ar** (v1.0-beta), no Replit | Tag `v1.0-beta`; `docs/deploy/replit.md` |
| 24/11/2026 | v1.0: identidade visual KiraSapiens NeuroTech, pente fino e QA; relatório final da AV6 enviado | Tag `v1.0`; `docs/av6/` |
| 27/11/2026 | Checklist Unificado de Entrega Final de Computação em Nuvem aberto no AVA | Issue #43 |
| 29/11/2026 | Incidente: senhas de laboratório em commits dos PRs #41 e #42, detectadas na revisão e nunca integradas; conteúdo refeito no PR #44 | `Computação-em-Nuvem/entrega-final/seguranca-credenciais.md` |
| 30/11/2026 | v1.0.1 no ar; medição de desempenho antes × depois; DL-11 e DL-12 | Tag `v1.0.1`; `docs/deploy/replit.md` |
| 01/12/2026 | **Apresentação final à banca (AV7)**; slides enviados no AVA (PR #52) | `docs/apresentacao/` |
| 01/12/2026 | 3ª publicação no LinkedIn e portfólio da AV5.3 enviado no AVA (PR #53) | `docs/av5/` |
| 01/12/2026 | Relatório final de Computação em Nuvem enviado no AVA (PR #54) | `Computação-em-Nuvem/entrega-final/` |
| 01 e 03/12/2026 | Notas do Projeto Aplicado III: AV7 e AV4 (01/12), AV6 (03/12) | Seção 4 |
| 14/12/2026 | Nota de Computação em Nuvem; **publicação cancelada no Replit**; encerramento acadêmico (DL-13) | Este documento |

## 4. Entregas e avaliações

### Projeto Aplicado III (professor Gustavo Stangherlin Cantarelli)

| Atividade | Peso | Prazo | Enviada em | Nota | Avaliada em | Material no repositório |
| --- | --- | --- | --- | --- | --- | --- |
| AV4: problema comparativo individual | 15% | 24/11/2026 | 18/11/2026 | **100/100** | 01/12/2026 | [`docs/av4/`](av4/); tags `av4-*` |
| AV6: relatório final do produto de dados | 20% | 24/11/2026 | 24/11/2026 | **95/100** | 03/12/2026 | [`docs/av6/`](av6/) |
| AV7: apresentação final para a banca | 20% | 01/12/2026 | 01/12/2026 | **100/100** | 01/12/2026 | [`docs/apresentacao/`](apresentacao/) |
| AV5.3: portfólio de divulgação extensionista (3ª publicação) | — | 02/12/2026 | 01/12/2026 | aguardando nota em 14/12/2026 | — | [`docs/av5/`](av5/) |

As demais atividades da unidade curricular (plano de trabalho, AV2, AV3 e publicações de
divulgação anteriores) não têm a nota registrada aqui.

### Computação em Nuvem (professor Felipe de Sousa Sovernigo)

| Atividade | Prazo | Enviada em | Nota | Avaliada em | Material no repositório |
| --- | --- | --- | --- | --- | --- |
| Entrega final do trabalho (Av2, Trabalho Prático Incremental, e Av3, Portfólio EaD) | 11/12/2026 | 01/12/2026, 10 dias antes do prazo | **97/100** | 14/12/2026 | [`Computação-em-Nuvem/entrega-final/`](../Computação-em-Nuvem/entrega-final/) |

## 5. Feedback dos professores, na íntegra

Transcrito do AVA, sem edição.

### Computação em Nuvem: entrega final (97/100)

Avaliado por Felipe de Sousa Sovernigo em 14/12/2026, às 09:10.

> Entrega de altíssimo nível técnico e editorial, com excelente clareza ao separar o
> ambiente real em produção (Replit Reserved VM) dos laboratórios de aula. Destacam-se a
> governança exemplar no GitHub (ruleset proteger-main sem bypass, 2FA e rastreabilidade
> detalhada de commits, PRs e revisões), a transparência financeira com prints reais de
> uso/faturamento e contenção de custos, o experimento de desempenho Antes × Depois
> executado diretamente no link público com melhoria já publicada (st.cache_resource, -45%
> no tempo de resposta), o diagrama unificado com 6 SPOFs e a completude do RUNBOOK.md. Os
> pequenos descontos devem-se a algumas evidências técnicas apenas referenciadas no
> repositório sem a saída bruta colada no PDF (gitleaks, restauração da Aula 8, incidente
> OOM e limpeza local), à ausência de evidência prática de rollback/failover no documento
> e ao resíduo de senhas de laboratório nos PRs fechados #41 e #42 (ainda que detectadas
> antes do merge e tratadas com transparência).

### Projeto Aplicado III: AV7, apresentação final para a banca (100/100)

Avaliado por Gustavo Stangherlin Cantarelli em 01/12/2026, às 15:53.

> Muito bem pensado em acessibilidade, muito boas análises e gráficos.
>
> Apresentações foram bem feitas.
>
> Gostei do Vinícius.
>
> Boa contextualização sobre o problema.
>
> Pensaram em acessibilidade.
>
> Trouxeram informações sobre governança e segurança.
>
> Trouxeram informações sobre o cliente (para vender o produto).

### Projeto Aplicado III: AV6, relatório final do produto de dados (95/100)

Avaliado por Gustavo Stangherlin Cantarelli em 03/12/2026, às 16:39.

> Esse template era apenas para o Planejamento.

O professor também deixou anotações no PDF entregue ("Ver PDF com anotações", no AVA),
que não estão transcritas aqui.

### Projeto Aplicado III: AV4, problema comparativo individual (100/100)

Avaliado por Gustavo Stangherlin Cantarelli em 01/12/2026, às 16:14, sem feedback escrito.

## 6. Onde perdemos pontos e o que aprendemos

### Computação em Nuvem (−3)

| Desconto | O que tínhamos | O que faltou | Lição |
| --- | --- | --- | --- |
| Evidências só referenciadas, sem a saída bruta no PDF: gitleaks, restauração da Aula 8, incidente OOM e limpeza local | As saídas estavam no repositório (`Computação-em-Nuvem/entrega-final/evidencias/` e os laboratórios das Aulas 8 e 13) e o PDF apontava para elas | O trecho relevante de cada saída dentro do próprio PDF | Quando a evidência é a saída de um comando, colar o trecho que prova o ponto no documento entregue, além do caminho do arquivo. O avaliador lê o PDF, não navega o repositório |
| Sem evidência prática de rollback e failover | O procedimento de rollback por tag estava no `RUNBOOK.md`, seção 10, e a republicação tinha tempo medido (cerca de 3 min) | Uma execução real registrada (volta a uma tag anterior e retorno) | Ensaiar o procedimento ao menos uma vez, num momento de baixo risco, e guardar horário, passos e tempo até a volta. O tempo de recriação do ambiente também não foi medido (DL-10) |
| Resíduo de senhas de laboratório nos PRs fechados #41 e #42 | Detecção na revisão, antes do merge; senhas invalidadas; conteúdo refeito com variáveis de ambiente (PR #44); incidente registrado com transparência | Não ter escrito as senhas em arquivo versionado. O GitHub guarda as referências de PRs fechados, e só o suporte dele pode apagá-las | Nunca escrever senha real, nem de laboratório, em arquivo versionado: variáveis de ambiente e `.env` fora do Git desde o primeiro commit, e varredura com `gitleaks` (e as regras de `gitleaks-radar.toml`) **antes** de abrir o PR, não só antes do merge |

### Projeto Aplicado III, AV6 (−5)

| Desconto | O que aconteceu | Lição |
| --- | --- | --- |
| "Esse template era apenas para o Planejamento." | O relatório final usou o modelo de documento da etapa de planejamento | Conferir, em cada entrega, qual modelo a atividade pede, e não reaproveitar o da etapa anterior |

### Outras lições do projeto

- **Medir antes de escalar.** A lentidão se resolveu no código, com cache
  (`st.cache_resource`), e não com uma máquina maior: −45% no Recorte territorial e −34% no
  Início, do clique até o resultado, na mesma VM e com o mesmo custo (DL-12).
- **Privacidade orienta a arquitetura.** Manter os artefatos fora do Git (R1) decidiu o
  provedor de hospedagem, descartou camadas gratuitas que publicam a partir do repositório
  e deu origem ao monitor que procura artefatos expostos.
- **Revisão em par é barreira de segurança.** As senhas do PR #41 foram encontradas na
  revisão, antes do merge. Depois disso, o ruleset `proteger-main` tornou PR, aprovação e
  CI obrigatórios para todos, inclusive para o dono do repositório.
- **Toda decisão registrada.** As 13 entradas do log de decisões explicam por que o projeto
  é como é, e nenhuma foi apagada: as que mudaram receberam "substituída" ou "cumprida".
- **Prazo com folga.** As entregas finais saíram antes do prazo (Nuvem, 10 dias antes; AV4,
  6 dias antes), o que deu tempo de revisar e corrigir sem pressa.

## 7. O projeto em números

Contagens feitas em 14/12/2026, antes deste PR.

| Indicador | Valor |
| --- | --- |
| Commits na `main` (sem merges) | 197: Samuel 120, Vinícius 46, Guilherme 31 |
| Commits na `main` (com merges) | 242 |
| PRs integrados | 48: Samuel 23, Vinícius 18, Guilherme 7 |
| PRs fechados sem integrar | 2 (#41 e #42, o incidente de 29/11) |
| Aprovações de PR | 50: Vinícius 33, Samuel 15, Guilherme 2 |
| Funções de teste | 311, em 14 arquivos de `tests/`, rodadas pelo CI (check `testes`) em todo PR |
| Decisões registradas | 13 (DL-01 a DL-13) |
| Versões publicadas | `v1.0-beta` (19/11), `v1.0` (24/11) e `v1.0.1` (30/11) |
| Dados de origem | 2,40 GB compactados, 7,51 GB de CSV, 17.744.217 registros (2019 a 2022) |
| Dados na hospedagem | 5 artefatos Parquet agregados, 12,6 MB (menos de 0,2% do volume original) |
| Desempenho (antes × depois, link público) | −45% no Recorte territorial e −34% no Início, do clique até o resultado |
| Monitoramento | Monitor externo a cada 3 h, com 25 sondagens de privacidade por execução |
| Tempo no ar | Cerca de 25 dias (19/11 a 14/12/2026) |
| Custo total da hospedagem | US$ 14,43 (seção 9) |

## 8. Arquitetura final em produção

| Camada | Como ficou |
| --- | --- |
| Entrada | Proxy do Replit, com TLS no domínio `*.replit.app`; só a porta 443 pública (a 80 só redirecionava) |
| Backend | Streamlit na porta interna 8501, numa Reserved VM compartilhada (0,5 vCPU e 2 GiB, região South America) |
| Dados | Os cinco artefatos Parquet no projeto privado do Replit, lidos em memória; fora do Git e da imagem Docker |
| Segurança | HTTPS; artefatos fora do servidor de estáticos; conta do Replit com um único membro; ruleset `proteger-main` e 2FA no GitHub; nenhuma credencial no código |
| Monitoramento | Alertas nativos do Replit e monitor externo no GitHub Actions (saúde do app e exposição de artefatos) |
| Operação | `RUNBOOK.md` com inicialização, health check, logs, alerta, incidentes, rollback, backup e encerramento |

Detalhes, alternativas descartadas e riscos em
[`Computação-em-Nuvem/entrega-final/arquitetura-final.md`](../Computação-em-Nuvem/entrega-final/arquitetura-final.md).

## 9. Desligamento da publicação e custo final

Em 14/12/2026, depois da nota de Computação em Nuvem, o PO:

1. **cancelou a publicação** no painel do Replit ("Cancelar publicação"). A opção "Pausar"
   foi descartada porque tira o app do ar, mas mantém o faturamento da VM;
2. conferiu o status **"Não publicado"** e o custo total do projeto no painel de Uso.

O código e a pasta `data/` do projeto privado não foram apagados. Prints em
[`deploy/evidencias/encerramento-2026-12-14/`](deploy/evidencias/encerramento-2026-12-14/).

| Recurso (painel de Uso, por projeto, 14/12/2026) | Custo |
| --- | --- |
| Hospedagem do projeto (Reserved VM) | US$ 12,52 |
| IA (Agent do Replit, configuração da publicação) | US$ 1,53 |
| Tráfego e dados | US$ 0,37 |
| Armazenamento | US$ 0,00 |
| **Total** | **US$ 14,43** |

Os US$ 12,52 de hospedagem correspondem a cerca de 602 horas a US$ 0,0208 por hora, ou
seja, os cerca de 25 dias em que a VM ficou ligada. O custo ficou dentro dos créditos
mensais do plano Core do PO (US$ 10 por mês com desconto de estudante e US$ 20 de
créditos), com a recarga automática desativada: não houve cobrança além dos créditos.

No GitHub, o agendamento do monitor externo foi removido
(`.github/workflows/monitor-producao.yml`) e o workflow foi desativado na aba Actions,
para não falhar a cada 3 horas com o app fora do ar.

## 10. Situação final dos recursos

| Recurso | Situação em 14/12/2026 |
| --- | --- |
| Publicação no Replit (Reserved VM) | **Cancelada** ("Cancelar publicação", que encerra a cobrança da VM); status "Não publicado" |
| Projeto privado no Replit (código e artefatos) | Guardado, sem publicação |
| Domínio `radarenem-projetoaplicado3-kirasapiens.replit.app` | Liberado pelo cancelamento; o link não responde mais |
| Monitor externo (GitHub Actions) | Sem agendamento e desativado; pode voltar por disparo manual |
| Repositório no GitHub | Público, como registro acadêmico e portfólio, sem novas funcionalidades |
| Proteção da `main` | Ruleset `proteger-main` ativo (PR, 1 aprovação e CI obrigatórios) |
| Versões | Última publicada: **v1.0.1** (`c212a7f`) |
| Microdados e artefatos | Fora do Git, como sempre (R1), nos computadores da equipe; podem ser refeitos com o ETL a partir dos zips do INEP |
| Publicação da AV5.3 no LinkedIn | No ar (<https://lnkd.in/p/dqf49gjF>) |

## 11. O que ficou de fora

| Item | Situação |
| --- | --- |
| Nota da AV5.3 | Aguardando avaliação em 14/12/2026 |
| Republicações da AV5.3 por Vinícius e Guilherme | Combinadas para depois que o alcance da publicação original caísse; ficam a critério de cada um |
| v1.1: compactar os artefatos em memória (DL-12, item 2) | Não feita; registrada como ideia |
| Resíduo das senhas de laboratório nos PRs #41 e #42 | Senhas invalidadas; as referências dos PRs fechados só podem ser apagadas pelo suporte do GitHub |
| Branches já integradas (41 no GitHub em 14/12/2026, além da `main`) | A apagar depois do merge deste PR (`Computação-em-Nuvem/entrega-final/limpeza.md`, seção 3) |
| Arquivamento do repositório | Opcional, pelo dono (Settings → Archive this repository), depois da nota da AV5.3 |

## 12. Como reativar ou continuar

**Para publicar de novo:**

1. Extrair os zips do INEP em `data/raw/` e gerar os artefatos com o ETL e os scripts dos
   módulos (`README.md`, Pipeline de dados).
2. Conferir os hashes (`docs/deploy/artefatos.sha256`) com `scripts/auditar_artefatos.py`.
3. Publicar no Replit seguindo [`docs/deploy/replit.md`](deploy/replit.md) e o
   [`RUNBOOK.md`](../RUNBOOK.md), seções 4 e 10.
4. Devolver o bloco `schedule` do monitor e reativar o workflow na aba Actions.

**Ideias para quem continuar:**

- Compactar os artefatos em memória (vetores numéricos só de leitura) para tirar a produção
  do limite de 2 GiB, com medição antes e depois (DL-12).
- Comprimir os arquivos estáticos do front-end, que pesavam cerca de 9 MB na primeira
  visita.
- Ter um segundo administrador ou uma conta institucional no provedor de hospedagem, para
  não depender da conta pessoal do PO (ponto único de falha 3 do relatório de Nuvem).
- Ensaiar e registrar um rollback real e medir o tempo de recriação do ambiente.
- Incluir as edições do ENEM posteriores a 2022, com a mesma regra do piso de 100.

## 13. Mapa dos documentos

| Assunto | Onde |
| --- | --- |
| Decisões do projeto | [`docs/decisoes/README.md`](decisoes/README.md) |
| Privacidade e LGPD | [`docs/privacidade.md`](privacidade.md) |
| Engenharia de dados (AV3) | [`docs/relatorio/AV3.md`](relatorio/AV3.md) e [`docs/stack/`](stack/) |
| Capítulos autorais (AV4) | [`docs/av4/`](av4/) |
| Relatório final do produto (AV6) | [`docs/av6/`](av6/) |
| Apresentação final (AV7) | [`docs/apresentacao/`](apresentacao/) |
| Divulgação extensionista (AV5.3) | [`docs/av5/`](av5/) |
| Entrega final de Computação em Nuvem | [`Computação-em-Nuvem/entrega-final/`](../Computação-em-Nuvem/entrega-final/) |
| Hospedagem, medições e encerramento da publicação | [`docs/deploy/replit.md`](deploy/replit.md) |
| Operação da produção | [`RUNBOOK.md`](../RUNBOOK.md) |
| Versões | [`docs/releases/README.md`](releases/README.md) |
| Uso de IA no projeto | [`docs/uso-de-ia.md`](uso-de-ia.md) |

## 14. Agradecimentos

Ao professor Gustavo Stangherlin Cantarelli, pela orientação do Projeto Aplicado III do
plano de trabalho à banca; ao professor Felipe de Sousa Sovernigo, pela disciplina de
Computação em Nuvem e pela avaliação detalhada da entrega final; aos coorientadores; e a
Milena Maredmi Corrêa Teixeira Veiga e Fernanda Tagima, pela participação na banca da
apresentação final.
