# Computação em Nuvem: entrega final do Radar ENEM

Checklist Unificado de Entrega Final (Av2, Trabalho Prático Incremental, e Av3, Portfólio EaD).
Disciplina de Computação em Nuvem, Prof. Felipe Sovernigo. Situação conferida em 30/11/2026.

## Identificação da equipe

| Campo | Preenchimento |
| --- | --- |
| **Equipe / Grupo** | Equipe G em Computação em Nuvem (Equipe KiraSapiens NeuroTech); Equipe A no Projeto Aplicado III (4ª fase CDIA, SENAI/SC) |
| **Repositório no GitHub** | <https://github.com/gilas-byte/projetoAplicado3> |
| **URL pública (Radar ENEM)** | <https://radarenem-projetoaplicado3-kirasapiens.replit.app> |
| **Health check** | <https://radarenem-projetoaplicado3-kirasapiens.replit.app/_stcore/health> (responde `ok`) |
| **Versão em produção** | `v1.0.1`, commit `c212a7f`, publicada em 30/11/2026 às 09:56 (build `ae45ab86`) |
| **Fonte deste PDF** | `Computação-em-Nuvem/entrega-final/relatorio-nuvem.md`, gerado por `gerar_pdf.py` na mesma pasta. Mapa das evidências: `README.md` da pasta |

| Integrante (nome completo) | Camada(s) da infraestrutura sob responsabilidade | Commits / evidências no GitHub |
| --- | --- | --- |
| **Samuel Silva de Rezende** (`kiraabin`, PO) | Hospedagem e operação no Replit: publicação e republicações, monitor externo, barreira de auditoria dos artefatos, painel, custos, IAM da conta e decisões (DL-06, DL-08, DL-10 a DL-12) | [`a791e19`](https://github.com/gilas-byte/projetoAplicado3/commit/a791e19) auditoria dos artefatos; [`13ab8ee`](https://github.com/gilas-byte/projetoAplicado3/commit/13ab8ee) checagem de saúde; [`9f642df`](https://github.com/gilas-byte/projetoAplicado3/commit/9f642df) monitor a cada 3 h; [`f9201ab`](https://github.com/gilas-byte/projetoAplicado3/commit/f9201ab) cache sem cópia; [`73559ac`](https://github.com/gilas-byte/projetoAplicado3/commit/73559ac) v1.0.1; PRs #33, #35 a #37, #39, #46 e #50 (painel, DL-11, DL-12, IAM, custos) |
| **Vinícius Joacir dos Anjos** (`vini20041994`) | Camadas de dados (RAW → TRUSTED → ANALYTICS), laboratórios das Aulas 3 a 13 aplicados ao Radar ENEM, medições de desempenho em produção, `RUNBOOK.md` e o PDF consolidado | [`a0e90a9`](https://github.com/gilas-byte/projetoAplicado3/commit/a0e90a9) Dockerfile e IaaS; [`96aa167`](https://github.com/gilas-byte/projetoAplicado3/commit/96aa167) armazenamento; [`da9a244`](https://github.com/gilas-byte/projetoAplicado3/commit/da9a244) redes; [`586846d`](https://github.com/gilas-byte/projetoAplicado3/commit/586846d) blindagem, gitleaks e `.env.example`; [`0991563`](https://github.com/gilas-byte/projetoAplicado3/commit/0991563) medição da produção; [`119365d`](https://github.com/gilas-byte/projetoAplicado3/commit/119365d) `RUNBOOK.md`; PRs #3 a #5, #27, #44, #45, #48 e #49 |
| **Guilherme da Silva Anselmo** (`gilas-byte`, dono do repositório) | Front-end e servidor de arquivos estáticos (superfície pública do app), administração do repositório e proteção da `main` | [`65409ac`](https://github.com/gilas-byte/projetoAplicado3/commit/65409ac) criação do repositório; [`b888e0b`](https://github.com/gilas-byte/projetoAplicado3/commit/b888e0b) fontes locais e estáticos restritos (DL-09); ruleset `proteger-main` (issue #47); PR #30 e revisão dos PRs #17, #35 e #38 |

Contagem de commits, PRs e aprovações na seção "Contribuição individual e versões", no fim.

## Situação dos 18 itens

| # | Item | Situação | Evidência principal |
| --- | --- | --- | --- |
| 1 | Segregação de rede e portas mínimas | ☑ Atendido | Diagrama final; `arquitetura-final.md` |
| 2 | Isolamento de dados e banco | ☑ Atendido | Monitor com 25 sondagens; teste de 30/11; print 12 |
| 3 | Zero credenciais no repositório | ☑ Atendido, resíduo documentado | `seguranca-credenciais.md`; `evidencias/01` e `02` |
| 4 | IAM e matriz de permissões | ☑ Atendido, risco aceito no Replit | `iam.md`; prints 12, 17, 18 e 19 |
| 5 | Logs, métricas e registro de falha | ☑ Atendido | Prints 04 a 06; `evidencias/04` e `05`; Aula 13 |
| 6 | Alerta operacional | ☑ Atendido | Print 02; `RUNBOOK.md`, seção 8 |
| 7 | Planilha de custos e ociosidade | ☑ Atendido | `custos.md`, `custos.tsv`; prints 07 a 11 |
| 8 | Pontos únicos de falha | ☑ Atendido | Diagrama final (6 pontos) |
| 9 | Consulta representativa | ☑ Atendido | Print 15 |
| 10 | Linha de base (antes) | ☑ Atendido (5 execuções) | `docs/deploy/medicoes/` |
| 11 | Melhoria técnica aplicada | ☑ Atendido | Commit `f9201ab` (PR #39) |
| 12 | Antes × depois | ☑ Atendido | Tabela e DL-12 |
| 13 | URL pública e deploy | ☑ Atendido | Prints 01, 13 a 16 |
| 14 | Arquitetura final | ☑ Atendido | Diagrama final; `arquitetura-final.md` |
| 15 | Camadas de dados | ☑ Atendido | Diagrama de dados |
| 16 | `RUNBOOK.md` | ☑ Atendido | `RUNBOOK.md` |
| 17 | Backup e recuperação | ☑ Atendido | `RUNBOOK.md`, seção 11; Aula 8 |
| 18 | Limpeza de recursos ociosos | ☑ Atendido | `limpeza.md`; prints 01, 08 e 09; `evidencias/03-limpeza-laboratorios.txt` |

## Apresentação do Radar ENEM

O Radar ENEM é o produto da Equipe KiraSapiens NeuroTech, registrada como Equipe A no
Projeto Aplicado III e como Equipe G em Computação em Nuvem. É um app web em que a pessoa
digita as suas notas do ENEM e vê em que posição elas ficam em relação aos participantes das
edições de 2019 a 2022, em quatro módulos: Início (posição geral, com o histograma da
distribuição), Recorte territorial (UF, região e Brasil), Equidade socioeconômica e Capital
escolar familiar. As comparações vêm de distribuições agregadas, calculadas a partir dos
microdados públicos do INEP, e nenhum grupo com menos de 100 participantes é exibido.

Para a disciplina de Computação em Nuvem, o que interessa é menos a tela e mais o ambiente
que a sustenta. O app é **sem estado**: não tem login nem banco, não grava o que a pessoa
digita (R6) e depende só de cinco arquivos Parquet agregados (12,6 MB), que ficam num projeto
privado do Replit, fora do Git (R1). Essas duas regras de privacidade orientaram quase todas
as decisões de infraestrutura deste documento: a escolha do provedor (item 14), o isolamento
dos dados (item 2), o monitor que procura artefatos expostos (itens 2 e 6) e a ausência de
banco e de segredos (itens 1 e 3).

O caminho até a produção seguiu os sete incrementos da disciplina: arquitetura e custos,
implantação inicial (beta no ar em 19/11/2026), armazenamento, redes e segurança,
monitoramento e custos, desempenho e cache e, por fim, produção e defesa, com a v1.0.1
publicada em 30/11/2026. A tabela de incrementos e versões, no fim do documento, liga cada
etapa ao PR e à tag correspondentes.

## Como ler este documento

O checklist avalia o ambiente que deixa o Radar ENEM disponível, seguro, observável e com
custo controlado. Por isso, o documento separa sempre duas coisas:

- **Implantado:** o que roda hoje pelo link público. É um app Streamlit sem estado numa
  Reserved VM do Replit (PaaS), sem banco, sem fila e sem API separada.
- **Laboratório ou proposta:** o que a equipe construiu e testou nas Aulas 5 a 13
  (contêiner Docker, PostgreSQL, proxy Nginx, redes separadas, VPC). Serve de evidência de
  domínio do tema e de caminho de evolução, mas **não existe em produção**.

Os prints do painel do Replit foram tirados em 30/11/2026, entre 14:50 e 15:15, só com
leitura, e tiveram o cartão, o e-mail do PO e os endereços de rede da VM tarjados
(`docs/deploy/evidencias/painel-2026-11-30/`). A linguagem segue o que foi verificado:
"nenhuma exposição detectada nos caminhos verificados" não é o mesmo que "não há exposição
possível".

### Diagrama final único (itens 1, 8 e 14)

![Ambiente implantado em produção; números em vermelho são os pontos únicos de falha](arquitetura-final.svg)

**Como ler o diagrama.** O visitante chega pela internet ao proxy do Replit, que termina o
TLS no domínio `*.replit.app` e é a única entrada pública (443 para HTTPS e WebSocket
seguro; a porta 80 só redireciona). Na camada privada fica a Reserved VM compartilhada, com
o processo do Streamlit na porta interna 8501 e os cinco artefatos em `data/analytics/`,
lidos em memória. O projeto privado do Replit recebe o código importado do GitHub e os
artefatos enviados à mão pelo PO, conferidos por hash antes de cada publicação; o
*Republish* copia o projeto para a VM em cerca de 3 min. No GitHub ficam o código, as
versões e a proteção da `main`, além do monitor que testa o link a cada 3 h. Os
computadores da equipe guardam a RAW e a TRUSTED e rodam o ETL (DuckDB) que gera os
artefatos. Os números em vermelho são os seis pontos únicos de falha do item 8, e o quadro
tracejado reúne o que foi laboratório ou proposta nas aulas (Docker, armazenamento de
objetos, PostgreSQL, rede em camadas, proxy Nginx) e **não** está em produção.

---

## Bloco 1: segurança, redes e observabilidade

Este bloco corresponde aos Incrementos 4 e 5 e às atividades EaD 4 e EaD 5. Os itens 1 a 4
respondem a quem e o que consegue chegar até o app e os dados; os itens 5 e 6, a como a
equipe enxerga o que acontece em produção; e o item 7, a quanto isso custa e como o gasto é
contido.

### Item 1. Segregação de rede e portas mínimas

O item pede o mapa das camadas pública e privada, o caminho do tráfego e só as portas
indispensáveis abertas. No Radar ENEM, a fronteira pública é o proxy do Replit: ele recebe o
visitante na porta 443, termina o TLS e repassa a conexão ao processo do Streamlit, que
escuta na porta interna 8501 e não é alcançável direto da internet. Atrás do app não há
outro serviço de rede: os dados são arquivos lidos do disco da própria VM. A tabela lista
todos os fluxos que existem em produção, inclusive os de administração e de monitoramento.

| Origem | Destino | Porta e protocolo | Camada | Situação |
| --- | --- | --- | --- | --- |
| Visitante | Proxy do Replit | **443** HTTPS e WebSocket seguro | Pública | Única porta pública |
| Visitante | Proxy do Replit | 80 HTTP | Pública | Responde 301 para o HTTPS |
| Proxy do Replit | App Streamlit na VM | 8501, interna | Privada | Sem acesso direto da internet |
| App | `data/analytics/*.parquet` | Leitura de arquivo local | Privada | Sem rede |
| GitHub Actions (monitor) | Proxy do Replit | 443, só GET | Pública | Health, página inicial e 25 sondagens dos artefatos |
| PO | Projeto no Replit | 443 (painel web) | Administração | Só o PO, único membro |

Não existe banco, cache nem SSH em produção, então nenhum desses serviços pode estar aberto
para `0.0.0.0/0`. O app não chama serviços de terceiros: sem telemetria do Streamlit e com as
fontes servidas de `app/static/` (DL-09). Riscos aceitos, porque só se corrigem com um proxy
próprio que o Replit não oferece: o endpoint `/_stcore/metrics` (contadores agregados) e a
falta dos cabeçalhos CSP e X-Frame-Options (AV6 e Aula 13).

A configuração do Streamlit (`.streamlit/config.toml`) reforça essa superfície mínima: sem
estatísticas de uso enviadas para fora (`gatherUsageStats = false`), erros mostrados só com o
tipo (`showErrorDetails = "type"`), proteção XSRF e CORS explícitas e servidor de estáticos
restrito a `app/static/`. Na porta 80, o proxy não serve conteúdo: responde 301 e leva o
navegador para o HTTPS (conferido em 30/11/2026).

**Laboratório (não implantado).** A Aula 11 separou o app em duas redes Docker, com o banco
sem porta publicada; a Aula 13 confirmou por varredura que só a porta do proxy ficava aberta
e que o banco era inalcançável a partir da DMZ. É a referência caso o app saia do PaaS.

**Evidências:** `arquitetura-final.md`, seção 1; `RUNBOOK.md`, seção 5; `.replit`;
`.streamlit/config.toml`; `Computação-em-Nuvem/aula13-blindagem/captura-2-portas.png`.

### Item 2. Isolamento de dados e banco

O item pede a comprovação de que o banco e os arquivos de dados otimizados não têm acesso
público direto. Como o Radar ENEM não tem banco, o que importa são os arquivos: os cinco
Parquet da camada ANALYTICS são o ativo mais sensível do produto, porque um deles guarda a
distribuição exata, que nunca deve sair do backend (ADR-001). A proteção foi montada em
camadas, para que uma falha isolada não exponha os arquivos: eles não entram no Git, não
entram na imagem Docker, não são servidos pelo servidor de estáticos e, ainda assim, são
procurados pelo monitor a cada execução.

O produto **não tem banco de dados**: não há cadastro, login nem gravação (R6). Os dados são
cinco artefatos Parquet agregados (12,6 MB), que o app lê do disco local. Comprovação de que
não têm acesso público direto:

1. **Fora do Git:** `.gitignore` bloqueia `/data/*` e `*.parquet`; na republicação de 30/11,
   os cinco Parquets estavam no servidor e os cinco apareceram no `git check-ignore`.
2. **Fora da imagem Docker** (laboratório): o `.dockerignore` é uma lista de permissão que
   só libera `requirements.txt`, `.streamlit/config.toml`, `app` e `scripts` e bloqueia
   `**/*.parquet`, `**/*.csv`, `**/*.zip` e `**/.env`.
3. **Fora do servidor web:** o servidor de estáticos só serve `app/static/` (DL-09).
4. **Sondagem a cada execução do monitor:** `scripts/checar_saude.py` tenta baixar os
   artefatos por 25 caminhos e falha com código 2 se algum responder com Parquet. Execução de
   30/11, 10:17: `artefatos_expostos: []` e `privacidade: protegido`
   (`evidencias/05-monitor-producao-2026-11-30.json`).
5. **Teste manual pelo link público** (`evidencias/04-requisicoes-producao.txt`):
   `/app/static/..%2f..%2fdata%2fanalytics%2fdist_notas.parquet` volta **400**; o caminho com
   `..` sem codificar é normalizado pelo proxy e termina na página HTML do app, e não no
   Parquet.
6. **Projeto privado com um único membro** (print 12) e publicação sem análises de
   visitantes nem widget de feedback (print 03).

Os cinco artefatos e a página que usa cada um estão no `RUNBOOK.md`, seção 2: `dist_notas`
(Início, histograma), `dist_exata` (Início, percentil exato), `dist_equidade` (Equidade
socioeconômica), `dist_territorial` (Recorte territorial) e `dist_capital` (Capital escolar
familiar). Nenhum deles aparece em imagens, capturas ou evidências deste documento (R1 e R3).

![Print 03: configurações da publicação, com análises, widget de feedback e "corrigir automaticamente" desligados](../../docs/deploy/evidencias/painel-2026-11-30/03-publicacao-configuracoes-b.jpg)

**Leitura do print 03.** Nas configurações da publicação, "corrigir automaticamente" está
desligado (o Agent não altera a publicação por conta própria), "bloquear vulnerabilidades
críticas" está ligado, e as análises de visitantes, o widget de feedback e o selo "Made with
Replit" estão desligados. Com isso, a publicação não coleta dados de quem visita o app.

**Evidências:** `.gitignore`; `.dockerignore`; `scripts/checar_saude.py`; aba Actions;
`evidencias/04` e `05`; DL-09.

### Item 3. Zero credenciais no repositório (e a regra eliminatória)

A regra eliminatória do checklist diz que qualquer senha, token, chave de API ou credencial
exposta no código ou no histórico do GitHub é falha crítica. Por isso, a verificação não
ficou no estado atual dos arquivos: cobriu todo o histórico, em todas as branches e tags,
com duas buscas complementares, uma automática (gitleaks) e uma dirigida (o valor exato das
senhas conhecidas). O ponto de partida é favorável: o app em produção não tem segredo para
guardar, porque não acessa banco, API paga nem serviço autenticado.

| Verificação | Resultado |
| --- | --- |
| gitleaks em todo o histórico das 37 branches e 6 tags (150 commits), com as regras padrão e uma regra extra para atribuição de senha (`gitleaks-radar.toml`) | 12 achados, **todos falsos positivos** classificados um a um (senha propositalmente errada, variável do psql, impressão digital pública de chave GPG, chave de exemplo da AWS) |
| Valor exato das três senhas de laboratório do PR #41 em todas as branches e tags | **0 ocorrências** |
| Padrões de chave do GitHub, da OpenAI, da AWS e de chave privada | 0 credenciais reais |
| `.env`, `.env.*` e `.streamlit/secrets.toml` | No `.gitignore`, nenhum versionado; `.env.example` só com nomes |
| Segredos do app em produção | **Nenhum**: as únicas variáveis são caminhos de arquivo (`RADAR_DIST_*`) |
| Barreira para segredos novos | Gancho de pre-commit com gitleaks (Aula 13) |

A regra extra (`gitleaks-radar.toml`) existe porque as regras padrão do gitleaks **não**
reconheceram as senhas de laboratório do PR #41: a auditoria da Aula 13 passou limpa com elas
no histórico. Desde 30/11/2026, a varredura usa as duas.

**Incidente tratado: senhas de laboratório no PR #41.**

| Campo | Registro |
| --- | --- |
| O que vazou | Três senhas de laboratório Docker local, copiadas dos roteiros das Aulas 9 e 11. Nenhuma valia fora de contêineres locais e descartáveis; o Radar ENEM publicado não tem banco, login nem senha |
| Detecção | 29/11/2026, na revisão do PR #41, antes do merge |
| Correção | Conteúdo refeito numa branch limpa, com as senhas lidas do ambiente (PR #44); PRs #41 e #42 fechados e branches antigas apagadas |
| Resíduo | O GitHub mantém `refs/pull/41/head` e `refs/pull/42/head`, e a aba "Files changed" desses PRs fechados ainda mostra os valores. Só o GitHub Support remove essas referências; como as senhas não valem em lugar nenhum, a mitigação adotada é a invalidação |
| Prevenção | `main` protegida (PR, aprovação e CI), varredura com a regra de senha antes de cada entrega e roteiros com `${VARIAVEL}` no lugar do valor |

As três senhas eram a do usuário `radar` e a do papel só de leitura do PostgreSQL de teste
(Aula 9) e a de um `exemplo.env` da rede em camadas (Aula 11), num PR aberto em 29/11/2026 e
**nunca integrado** à `main`. A detecção veio da revisão do PR pelo PO, com uma busca por
`PASSWORD`, antes do merge: a revisão em par, exigida pelo Plano de Trabalho, funcionou como
barreira. O registro é feito de forma transparente de propósito: quem abrir o PR #41
encontra o incidente já documentado, com causa, impacto, correção e prevenção.

**Evidências:** `seguranca-credenciais.md`; `evidencias/01-gitleaks-historico.txt`;
`evidencias/02-varredura-senhas-laboratorio.txt`; `gitleaks-radar.toml`; PR #44.

### Item 4. IAM, matriz de permissões e plano de correção

O item pede a tabela de acessos da equipe, com quem acessa o quê, o papel atribuído e a
justificativa, e o plano de correção das pendências encontradas na auditoria (EaD 4).

A matriz segue o princípio do menor privilégio: cada pessoa ou processo tem só o papel de que
precisa para a sua tarefa, e o visitante do app não tem acesso a nenhum arquivo de dados.

| Recurso | Quem | Papel | Pode | Por quê |
| --- | --- | --- | --- | --- |
| Repositório GitHub (público) | Guilherme (`gilas-byte`) | Dono (admin) | Configurar o repositório e o ruleset | Criou o repositório |
| | Samuel e Vinícius | Escrita | Branches e PRs; integrar **só por PR** | Desenvolvem e revisam |
| Branch `main` | Todos, inclusive o dono | Ruleset `proteger-main`, sem bypass | Mudar só por PR com 1 aprovação e o check `testes`; sem force push nem exclusão | Revisão em par e CI obrigatórios |
| GitHub Actions | Workflows | Token com `contents: read` no monitor | Só GET no link público | Nenhum segredo configurado |
| Conta e projeto no Replit | Samuel (PO) | Único membro, administrador | Publicar, ver logs, métricas e custo | Dono da assinatura que paga a VM |
| | Agent do Replit | Assistente | Só o que o PO pede em prompt fechado, sem alterar código | DL-08, item 4 |
| App publicado | Qualquer pessoa | Visitante anônimo | Usar o app; nada é gravado | Produto público |
| Artefatos da ANALYTICS | Processo do app | Leitura local | Ler os arquivos | Única fonte das consultas |
| | Visitante | **Nenhum** | Não consegue baixar (25 sondagens) | ADR-001 |
| RAW e TRUSTED | Equipe, localmente | Local | Rodar o ETL | Reproduzíveis com hash |

**Como ler a matriz.** São três ambientes, com donos diferentes. O GitHub guarda o código e
é administrado pelo Guilherme, dono do repositório; o ruleset `proteger-main` vale para
todos, inclusive para ele, e nenhuma mudança chega à `main` sem PR, aprovação de outro
integrante e o check `testes`. O Replit guarda a publicação e os artefatos e tem um único
membro, o PO, que paga a assinatura e é o único a ver o uso e o faturamento (prints 07 a
11). O app publicado é aberto a qualquer pessoa, mas o visitante só usa as páginas: não lê
arquivos nem grava nada. O código e a documentação são públicos para leitura, porque o
repositório da disciplina é aberto. A matriz completa, com a evidência de cada linha, está
em `iam.md`.

![Print 12: espaço de trabalho do Replit com um único membro (o PO) e nenhum convidado](../../docs/deploy/evidencias/painel-2026-11-30/12-replit-colaboradores.jpg)

**Plano de correção (EaD 4):**

| Pendência | Ação | Situação |
| --- | --- | --- |
| `main` sem proteção (Aula 13) | Ruleset `proteger-main` (id 28390611): PR com 1 aprovação, check `testes`, sem exclusão nem force push, sem bypass. Efeito conferido: o PR #46 ficou `blocked` sem aprovação | **Resolvida** em 30/11/2026 (issue #47) |
| Senhas de laboratório no PR #41 | Branch limpa (PR #44) e varredura com regra de senha | **Resolvida**; resíduo documentado no item 3 |
| Conta do Replit com um único administrador e **sem segundo fator** | Os controles avançados (SSO SAML, provisionamento e logs de auditoria) exigem o plano Enterprise (prints 17 e 18). Mitigação: senha exclusiva; a conta do PO no GitHub, que guarda o código e a proteção da `main`, usa 2FA com aplicativo autenticador (print 19); nenhum dado de usuário no Replit; recriação documentada em 30 a 60 min | **Risco aceito pelo PO**. Melhoria de custo zero recomendada: 2FA no e-mail de login do Replit |
| Repositório na conta pessoal de um integrante | Ruleset sem bypass vale também para o dono | **Aceita** |
| `/_stcore/metrics` e cabeçalhos ausentes | Só corrigível com proxy próprio | **Risco aceito** (AV6 e Aula 13) |

![Print 17: no Replit, SSO, provisionamento e logs de auditoria exigem o plano Enterprise](../../docs/deploy/evidencias/painel-2026-11-30/17-conta-avancado-autenticacao.png)

![Print 19: autenticação em dois fatores (aplicativo autenticador) configurada na conta do PO no GitHub](../../docs/deploy/evidencias/painel-2026-11-30/19-github-2fa-po.png)

![Print 18: configurações de segurança e de privacidade da conta, também restritas ao plano Enterprise](../../docs/deploy/evidencias/painel-2026-11-30/18-conta-avancado-seguranca-privacidade.png)

**Leitura dos prints 17, 18 e 19.** Os prints 17 e 18 mostram por que os controles
avançados não foram ligados: no Replit, SSO SAML, provisionamento de membros, logs de
auditoria e as configurações de segurança e de privacidade da conta (como a verificação de
segurança obrigatória e as implantações privadas) são do plano Enterprise. O print 19 mostra
a compensação adotada: a conta do PO no GitHub, que guarda o código e a proteção da `main`,
usa dois fatores com aplicativo autenticador, sem expor código, QR code nem e-mail.

O risco que sobrou na conta do Replit é de acesso: quem obtiver a senha, ou o acesso ao
e-mail de login, controla a publicação, e perder a conta derruba a operação. Por isso a
melhoria recomendada, de custo zero, é o segundo fator na conta de e-mail usada no login do
Replit, que é o caminho de recuperação da senha.

**Evidências:** `iam.md`; issue #47; prints 12, 17, 18 e 19.

### Item 5. Logs, métricas e registro de falha

O item pede logs reais de requisições de sucesso e de erro, a medição de recursos e de tempo
de resposta (CPU, memória e rede) e o registro de ao menos uma falha. As evidências vêm de
três fontes que se completam: o painel do Replit (logs da publicação e métricas da VM), as
sondagens feitas de fora pelo link público e o laboratório da Aula 13, em que uma falha real
foi provocada, investigada e corrigida.

**Logs da publicação** (print 04): a aba Registros mostra os `healthcheck failed` durante a
partida e o `Uvicorn server started` quando o servidor fica pronto. Na republicação de 30/11,
nenhum `Traceback`, `Exception`, `Killed` ou OOM.

![Print 04: registros da publicação, com as falhas de health da partida e o servidor iniciado](../../docs/deploy/evidencias/painel-2026-11-30/04-publicacao-registros.jpg)

**Leitura do print 04.** A sequência de `healthcheck failed ... returned status 500` (42
vezes em 30/11) é o tempo de carga dos artefatos na partida, e não um erro do app: ela some
quando o servidor sobe (`Uvicorn server started`) e não volta depois que o app fica no ar.
Nada do que o usuário digita aparece no log (R6): as notas trafegam pelo WebSocket e o
código não as escreve. Os endereços de rede da VM que o Streamlit escreve no log foram
cobertos antes de o print entrar no repositório.

**Métricas da VM e das requisições** (prints 05 e 06): status HTTP nas últimas 24 h,
histograma de duração das requisições, CPU em torno de 8% (picos na partida) e memória em
cerca de 1.890 MiB de 2 GiB, estável (DL-12, item 12). **Rede:** o tráfego de dados da
publicação somou 3,36 GiB no ciclo de cobrança (print 08; item 7).

![Print 05: status HTTP em 24 h e duração das requisições na semana](../../docs/deploy/evidencias/painel-2026-11-30/05-monitoramento-http-latencia.jpg)

![Print 06: CPU e memória da publicação nas últimas 6 horas](../../docs/deploy/evidencias/painel-2026-11-30/06-monitoramento-cpu-memoria-6h.jpg)

**Referência de uso normal** (`RUNBOOK.md`, seção 7). Na beta de 19/11, com `st.cache_data`,
a memória teve pico de 838 MiB (41% dos 2 GiB) e média de 782 MiB, e a CPU, média de 16% e
pico de 50%. Na v1.0.1, a memória fica em cerca de 1.890 MiB (cerca de 92%), estável desde as
10:15 de 30/11 e sem crescimento, e a CPU em cerca de 8%, com picos de 110% e 55% na partida a
frio. A troca de cache do item 11 trocou CPU por memória fixa: menos processamento por
consulta e mais memória ocupada o tempo todo. É essa margem pequena que o alerta proposto
(item 6) e a DL-12 acompanham.

**Requisições de sucesso e de erro, de fora do Replit** (30/11/2026;
`evidencias/04-requisicoes-producao.txt` e `evidencias/05-monitor-producao-2026-11-30.json`).
O Streamlit não registra requisições no próprio log (achado da Aula 13), então o registro por
requisição vem do monitor e destas sondagens:

| Requisição | Código | Tempo | Leitura |
| --- | --- | --- | --- |
| `GET /_stcore/health` | 200 | 0,39 s | Sucesso |
| `GET /` (página inicial) | 200 | 0,43 s | Sucesso |
| `GET /app/static/fonts/OFL.txt` | 200 | 0,27 s | Sucesso: conteúdo estático permitido |
| `GET /media/inexistente.png` | 404 | 0,28 s | Erro esperado |
| `GET /app/static/..%2f..%2fdata%2fanalytics%2fdist_notas.parquet` | 400 | 0,19 s | Erro esperado: tentativa de sair da pasta estática |
| `GET http://…/` (porta 80) | 301 | — | Redireciona para o HTTPS |
| Monitor no GitHub Actions: 5 × health e 5 × página | 10 × 200 | p50 de 616 e 679 ms | Execução 46426945669, sem falhas |

A tabela mostra os dois lados que o checklist pede: respostas 200 nos caminhos legítimos e
erros esperados nos caminhos que não deveriam funcionar. O 400 é o resultado mais importante
para a privacidade: a tentativa de sair da pasta de estáticos com `..` codificado é recusada
antes de chegar a qualquer arquivo de dados.

**Falha registrada (laboratório, Aula 13).** Uma falha de memória foi injetada às cegas no
contêiner do app (limite de 200 MiB contra um pico de 1,22 GiB). O health continuou `200` até
o primeiro uso real; o processo morreu com `OOMKilled=true` ao abrir o Recorte territorial. A
causa foi achada com `docker inspect` antes de reiniciar, e o limite, corrigido com
`docker update`. **MTTR de 61 s.** Lição levada ao alerta e ao `RUNBOOK.md`: o health sozinho
não pega falta de memória. No mesmo laboratório, o log de acesso do proxy registrou `200` ×
6.638, `404` × 1.577 e nenhum `5xx` numa rajada de 6.000 requisições.

**Evidências:** prints 04 a 06; `RUNBOOK.md`, seção 7; `evidencias/04` e `05`;
`Computação-em-Nuvem/aula13-blindagem/evidencias/07-carga-metricas.txt`, `08-logs.txt` e
`09-incidente.txt`.

### Item 6. Alerta operacional

O item pede ao menos um alerta definido de forma objetiva: métrica monitorada, limiar ou
gatilho, impacto esperado e ação de resposta. A equipe separou o que está **ativo** em
produção do que foi **proposto** na Aula 13 e depende de recursos que o plano atual não
oferece. O alerta ativo combina dois olhares: o do próprio Replit, que avisa por e-mail
quando o app sai do ar, e o do monitor externo no GitHub Actions, que testa o link como um
visitante e ainda procura os artefatos.

| Campo | **Ativo** | **Proposta** (Aula 13) |
| --- | --- | --- |
| Métrica | Tempo de atividade e monitoramento nativos do Replit; health, página e 25 sondagens de privacidade pelo monitor externo | Health sintético a cada 30 s; evento de OOM; memória em relação aos 2 GiB |
| Limiar | Replit: app fora do ar; monitor: qualquer falha numa execução (a cada 3 h) | **Crítico:** 2 falhas seguidas do health (1 min) ou qualquer OOM. **Aviso:** memória acima de 1.950 MiB (cerca de 95%) por 5 min ou qualquer reinício por falta de memória; o uso normal da v1.0.1 é de cerca de 92% (DL-12) |
| Notificação | E-mail do Replit ao PO (ligado, print 02) e e-mail do GitHub | Igual, com checagem de 30 s |
| Impacto | Página em branco ou "Connecting"; quem estava numa consulta perde o resultado | Igual |
| Ação | `RUNBOOK.md`, seção 9: investigar antes de reiniciar; rollback por tag se a causa for o código; tirar do ar se houver artefato exposto | Igual |

![Print 02: e-mail de tempo de atividade e alertas de monitoramento ligados na publicação](../../docs/deploy/evidencias/painel-2026-11-30/02-publicacao-configuracoes-a.jpg)

**Leitura do print 02.** Nas configurações da publicação, o e-mail de tempo de atividade e os
alertas de monitoramento estão ligados, e a recarga automática aparece como não
configurada, o que também faz parte da contenção de custo (item 7). Na aba Alertas do
Monitoramento, não havia alerta ativo em 30/11.

O limiar de aviso da proposta (1.950 MiB) fica entre o uso normal da v1.0.1 (cerca de 1.890
MiB) e o teto da VM (2 GiB): permite agir antes de um reinício por falta de memória sem
disparar com o uso de todo dia. A lição da Aula 13 explica por que a proposta inclui
memória e OOM, e não só o health: no incidente simulado, o health continuou respondendo 200
até o primeiro uso real que derrubou o processo.

**Limitação do monitor externo:** o GitHub atrasa ou pula execuções agendadas (17 execuções
de 25/11 a 30/11, menos da metade das previstas). Os alertas nativos do Replit cobrem esse
intervalo, e o monitor é disparado à mão depois de cada publicação.
O GitHub também desativa workflows agendados depois de 60 dias sem atividade no repositório,
um ponto a acompanhar se o projeto continuar depois da avaliação (`RUNBOOK.md`, seção 8).

### Item 7. Custos, riscos de cobrança e contenção

O item pede a estimativa mensal atualizada dos serviços usados na nuvem, os riscos de
cobrança inesperada e as medidas práticas de contenção (EaD 5). Os valores abaixo não são de
calculadora: vêm do painel de Uso do Replit, no ciclo de cobrança em curso, e a projeção de
mês cheio parte deles.

Planilha: `custos.tsv`. Valores reais do painel de Uso (ciclo de 06/11 a 05/12/2026).

| Item | Real no ciclo | Mês cheio (projeção) |
| --- | --- | --- |
| VM sempre ativa (0,5 vCPU, 2 GiB), US$ 0,0208 por hora | US$ 5,57 (267,88 h, desde 19/11) | US$ 15,18 (730 h) |
| Agent do Replit | US$ 1,53 | US$ 0 a 2 |
| Tráfego, US$ 0,05 por GiB | US$ 0,17 (3,36 GiB) | cerca de US$ 0,25 |
| Armazenamento | US$ 0,00 | US$ 0,00 |
| **Total do Radar ENEM** | **US$ 7,27** | **cerca de US$ 15,4 a 17,4** |

Desde 19/11, o Radar ENEM gastou cerca de US$ 0,52 por dia, o que confirma a estimativa de
cerca de US$ 15 por mês feita em 16/11 (`docs/av6/nuvem.md`, seção 6). A VM sempre ligada
responde por quase todo o custo; o Agent do Replit só gasta quando há configuração ou
republicação, e o tráfego para os visitantes somou US$ 0,17 no ciclo.

**Quem paga:** o plano Replit Core do PO. O preço de tabela é US$ 20 por mês (print 10), mas o
PO paga US$ 10 com o desconto de estudante (recibos no print 11) e recebe os mesmos US$ 20 de
créditos de uso. No ciclo, a conta inteira gastou US$ 8,79 e restam US$ 11,21. Para a equipe, o custo adicional é
zero **enquanto existir a assinatura do PO**.

![Print 07: uso da conta no ciclo, com US$ 8,79 gastos, US$ 11,21 restantes e o gasto diário](../../docs/deploy/evidencias/painel-2026-11-30/07-uso-resumo.jpg)

![Print 08: custo por recurso no ciclo (VM, Agent e tráfego)](../../docs/deploy/evidencias/painel-2026-11-30/08-uso-por-recurso.jpg)

**Revisão da estimativa da AV1:** previa R$ 0,00 na camada gratuita do Streamlit Community
Cloud ou do Hugging Face Spaces. Mudou para cerca de US$ 15 por mês porque essas plataformas
publicam a partir do repositório e exporiam os artefatos (R1); o Replit aceita os artefatos
num projeto privado, e a Reserved VM evita a partida a frio do Autoscale.

| Risco de cobrança | Contenção |
| --- | --- |
| VM esquecida ligada depois da avaliação | DL-11 define quando desligar; `RUNBOOK.md`, seção 12, diz como |
| Troca para VM dedicada (cerca de US$ 35) | DL-12: primeiro compactar os artefatos na v1.1 |
| Uso do Agent | Prompt fechado; "corrigir automaticamente" desligado (print 03) |
| Recarga automática de créditos | **Desativada** (print 10): o gasto não passa dos créditos sem ação do PO |
| Autoscale sem revisão | Mudar o tipo exige cancelar e publicar de novo; decisão por DL |
| Outro projeto na mesma conta | "Neo Trajetória" (US$ 1,52), fora do escopo, acompanhado por projeto (print 09) |

Não há alerta de gasto configurável nas telas de Uso e Faturamento; o teto de US$ 20 com aviso
em 70% (Aula 13) fica como proposta, e a contenção ativa é a recarga automática desligada.

Há ainda um risco que não é de gasto a mais, e sim de pagamento que acaba: se a assinatura
do PO terminar, o app sai do ar. O passo a passo de recriação em outra conta está em
`docs/deploy/replit.md`, com RTO estimado de 30 a 60 min (item 17). Até o desligamento, o PO
confere toda semana o painel de Uso, por recurso e por projeto (`custos.md`, seção 4).

![Print 10: plano Replit Core (preço de tabela US$ 20 por mês) com a recarga automática desativada; dígitos do cartão cobertos](../../docs/deploy/evidencias/painel-2026-11-30/10-faturamento-plano.jpg)

![Print 11: recibos do plano: US$ 10,00 pagos por mês, com o desconto de estudante](../../docs/deploy/evidencias/painel-2026-11-30/11-faturamento-recibos.jpg)

**Leitura dos prints 07, 10 e 11.** O print 07 mostra o uso da conta inteira no ciclo
(US$ 8,79 gastos e US$ 11,21 restantes dos créditos) e o gráfico de gasto diário, que sobe a
partir de 19/11, quando a VM do Radar ENEM foi ligada. O print 10 mostra o plano atual, Replit
Core, e a recarga automática desativada; os dígitos do cartão foram cobertos antes de o print
entrar no repositório. O print 11 mostra os recibos mensais de US$ 10,00, pagos em outubro e
em novembro de 2026.

**Evidências:** `custos.md`; `custos.tsv`; prints 07 a 11; DL-11.

---

## Bloco 2: disponibilidade e desempenho

Este bloco corresponde ao Incremento 6 e à atividade EaD 6. O checklist pede que a equipe
mapeie os pontos críticos de indisponibilidade e faça um experimento mínimo de desempenho:
medir antes, aplicar uma melhoria concreta e medir depois. No Radar ENEM, o experimento foi
feito no próprio link público, com a mesma ferramenta e o mesmo método nas duas medições,
para que a diferença viesse da melhoria e não da forma de medir.

### Item 8. Pontos únicos de falha

O item pede os pontos críticos marcados no diagrama do Radar ENEM e uma proposta de
mitigação justificada por custo × benefício (balanceamento de carga, redundância ou zonas de
disponibilidade). A equipe identificou seis pontos únicos de falha, numerados no diagrama
final. Para cada um, a tabela separa o que já mitiga o risco hoje do que poderia ser feito e
diz se a mitigação extra compensa no contexto de um app acadêmico, sem estado e com acesso
esporádico.

Números do diagrama final.

| # | Ponto único | Impacto | Mitigação atual | Mitigação possível | Custo × benefício |
| --- | --- | --- | --- | --- | --- |
| 1 | **VM única** | App fora do ar até reiniciar | Replit reinicia o processo; alertas por e-mail; republicação em cerca de 3 min | Duas réplicas com balanceamento de carga | Não compensa: app sem estado, acesso esporádico; dobraria o custo para ganhar minutos |
| 2 | **Região única**, sem zonas de disponibilidade | Falha regional derruba o app | RTO de recriação de 30 a 60 min | Segunda região ou zona | Não compensa no escopo: risco baixo e nenhum dado de usuário a perder |
| 3 | **Conta única do PO no Replit** | Perda da conta ou fim da assinatura derruba a operação | Recriação documentada no GitHub; senha exclusiva | Segundo administrador ou conta institucional | Baixo custo, alto benefício: recomendado se o projeto continuar |
| 4 | **Artefatos num só projeto** | Arquivo corrompido quebra as consultas | Cópia de referência, hash conferido, restauração testada | Armazenamento de objetos com versionamento | Não compensa: mudam no máximo uma vez por edição do ENEM |
| 5 | **Monitor externo a cada 3 h** | Queda percebida com atraso | Alertas nativos do Replit cobrem o intervalo | Checagem de 30 s externa | Os alertas do Replit já fecham a lacuna sem custo |
| 6 | **Memória perto do limite** (~1,9 GiB de 2 GiB) | Reinício por OOM com tráfego atípico | Uso estável; gatilho de ação na DL-12 | Compactar os artefatos (v1.1) ou VM dedicada | Compactar custa só desenvolvimento; a VM dedicada mais que dobra o custo |

**Leitura do custo × benefício.** O padrão da tabela é que a redundância de infraestrutura
(réplicas com balanceamento, segunda região ou zona, armazenamento de objetos) custaria caro
para proteger um serviço sem dados de usuário, que se republica em cerca de 3 min e se
recria do zero em menos de uma hora. A única mitigação recomendada de imediato é
organizacional e barata: um segundo administrador ou uma conta institucional (ponto 3), se o
projeto continuar depois da avaliação. O ponto 6, memória, já tem caminho definido na
DL-12: compactar os dados em memória antes de pensar numa máquina maior.

### Item 9. Consulta representativa

O item pede a descrição clara da consulta ou rota crítica escolhida para o teste de
desempenho. A escolha seguiu dois critérios: ser uma consulta que o usuário de fato faz e
ser a mais exigente do app.

**Recorte territorial, Matemática, edição 2022, nota 650, UF SC.** É a rota mais pesada (o
maior artefato, com cerca de 2,2 milhões de linhas carregadas na primeira abertura) e a que
mais sofria com a cópia do cache. Calcula o percentil na UF, na região e no Brasil, com a
probabilidade de superioridade. Resultado esperado: SC 76,4%, Sul 77,8%, Brasil 81,4%.
Consulta de controle: página Início, mesma nota, **81,4%** (relatório da AV6, seção 4.3).

A consulta de controle não mede desempenho: serve para conferir, com um valor conhecido, que
o app responde certo de ponta a ponta. É a mesma usada no `RUNBOOK.md` (seção 6) depois de
cada publicação.

![Print 15: consulta representativa no link público (SC 76,4%, Sul 77,8%, Brasil 81,4%)](../../docs/deploy/evidencias/painel-2026-11-30/15-app-territorial-resultado.jpg)

### Item 10. Medição de linha de base (antes)

O item pede o registro objetivo do tempo de resposta ou do consumo de recursos antes da
otimização, com ao menos 3 execuções. A equipe fez 5 execuções por consulta.

`scripts/medir_producao.py` (Playwright 1.60, Chromium 148), de fora do Replit, pelo link
público, **5 execuções por consulta**, cada uma numa sessão nova, cache frio. Mede a abertura
até o formulário ficar utilizável, o clique até o resultado e o valor exibido.

- **Quando:** 29/11/2026, 23:17, antes de qualquer republicação.
- **Versão:** código do PR #38 (rodapé `f2d6a92`), artefatos com `st.cache_data`.
- **Resultado:** territorial com 18,0 s na primeira abertura e 1,82 s de p50 do clique ao
  resultado; todas as execuções com o valor esperado.
- **Arquivo:** `docs/deploy/medicoes/producao-antes-2026-11-29.json` e capturas.

O método foi pensado para ser repetido sem ambiguidade: cada execução abre uma sessão nova do
navegador, sem cache, de fora do Replit, e o script confere o valor exibido, para que uma
resposta errada e mais rápida não conte como melhoria. Por isso o app não foi aquecido antes
da medição (`RUNBOOK.md`, seção 4): a linha de base foi tirada com o cache frio, e a
comparação só vale nas mesmas condições.

### Item 11. Melhoria técnica aplicada

O item pede a descrição e a evidência, no código ou na infraestrutura, de uma melhoria
concreta (cache, pré-cálculo, formato colunar, particionamento ou ajuste de instância). A
melhoria escolhida é de cache; o formato colunar já era usado desde o início, com os
artefatos em Parquet.

**Artefatos em `st.cache_resource` no lugar de `st.cache_data`** (commit `f9201ab`, PR #39).
O `st.cache_data` devolve uma cópia do objeto a cada execução da página (até 37 MB por clique
no territorial). O `st.cache_resource` devolve o mesmo objeto, congelado (`congelar()` em
`app/ui.py`) para não ser alterado. No teste local, a página territorial caiu de **611 ms para
23 ms** por execução. A publicação também passou a rodar sem observador de arquivos. Foi para
produção em 30/11/2026 (v1.0 e, em seguida, v1.0.1).

A melhoria ataca o custo que aparecia na linha de base: no Recorte territorial, cada clique
copiava dados que não mudam entre as consultas. Trocar o tipo de cache elimina essa cópia,
não exige máquina maior e não muda nenhum resultado exibido, o que as medições conferem pelo
valor mostrado em cada execução.

### Item 12. Antes × depois, desempenho × custo e revisão arquitetural

"Depois": 30/11/2026, 10:14, v1.0.1 (rodapé `c212a7f`), mesma máquina e rede, cache frio.
Tempos em segundos; "seguintes" são as execuções 2 a 5 (p50 / p95).

| Consulta | Medida | Antes | Depois | Variação (p50) |
| --- | --- | --- | --- | --- |
| Territorial | Primeira abertura (carga) | 18,0 | 13,3 | −26% |
| Territorial | Primeira execução: clique até o resultado | 2,15 | 1,14 | −47% |
| Territorial | Seguintes: clique até o resultado | 1,82 / 1,84 | 1,01 / 1,01 | **−45%** |
| Territorial | Seguintes: carga | 3,24 / 3,57 | 4,27 / 5,14 | +32% |
| Início | Seguintes: clique até o resultado | 0,51 / 0,59 | 0,34 / 0,34 | **−34%** |
| Início | Seguintes: carga | 2,09 / 2,19 | 4,38 / 4,85 | +110% |

As linhas de carga que pioraram (+32% e +110%) não medem o trabalho do servidor sobre os
dados: incluem o download do front-end e dependem da rede do cliente, como explicam as
limitações abaixo. Por isso a comparação de desempenho se apoia no tempo do clique até o
resultado, que é o mesmo trabalho nas duas medições.

**Desempenho × custo.** O ganho comparável (clique até o resultado: −45% e −34%) veio **na
mesma VM e com o mesmo custo** (cerca de US$ 15 por mês); a VM dedicada de cerca de US$ 35 não
foi necessária. O custo da melhoria apareceu na memória: o cache compartilhado ocupa cerca de
1,9 GiB dos 2 GiB, contra 838 MiB na beta, porque os artefatos ficam como tuplas de objetos
Python. A DL-12 mantém a v1.0.1 (memória estável, sem vazamento) e prevê compactar os dados em
memória na v1.1, antes de qualquer troca de máquina.

**Limitações declaradas:** horários diferentes (23h e 10h) sem medir a rede do cliente nos
dois (o monitor, sempre da mesma origem, não mostra servidor mais lento no "depois"); a carga
mais lenta inclui o download do front-end sem compressão (cerca de 9 MB na primeira visita);
o tempo "até a página completa" não é comparável e ficou fora da tabela
(`docs/deploy/replit.md`).

**Revisão arquitetural final:** mantidos o PaaS, a Reserved VM compartilhada, a região South
America, os artefatos fora do Git, o monitor e os alertas nativos. Evolução v1.1: artefatos
compactos em memória e compressão dos estáticos. Descartados por custo × benefício: réplicas,
segunda região, VM dedicada e armazenamento de objetos.

**Conclusão do bloco.** O experimento mostrou que o gargalo estava no código, e não na
máquina: a troca de cache entregou a maior parte do ganho sem custo novo e deixou explícito
o novo limite do ambiente, a memória. Esse limite passa a ser o principal ponto de atenção da
operação, acompanhado no item 5 (referência de uso), no item 6 (alerta proposto), no item 8
(ponto 6) e na DL-12.

---

## Bloco 3: base arquitetural, persistência e produção

Este bloco corresponde aos Incrementos 1, 2, 3 e 7 e reúne a base do ambiente: o link
público e o processo de deploy, a arquitetura final, a camada de dados, a documentação
operacional, o backup e a limpeza do que não é mais usado.

### Item 13. URL pública, funcionamento de ponta a ponta e deploy

O item pede o link ativo e acessível de fora, a captura do navegador mostrando o
funcionamento de ponta a ponta e a documentação do serviço de hospedagem, das variáveis de
ambiente e do processo de deploy (Incrementos 2 e 7).

- **URL:** <https://radarenem-projetoaplicado3-kirasapiens.replit.app>, no ar desde
  19/11/2026, hoje com a v1.0.1 (print 01: publicação **Ao vivo**, South America,
  0,5 vCPU / 2 GiB, compartilhamento público).
- **Checagem de 30/11/2026, 10:05, de fora do Replit:** `checar_saude.py --vezes 20` com saída
  0, health 20 de 20, página 20 de 20 e nenhum artefato exposto.
- **Hospedagem e deploy:** `RUNBOOK.md` (seções 1 a 4 e 10) e `docs/deploy/replit.md`, com o
  registro de cada republicação.
- **Variáveis de ambiente:** `.env.example` e `RUNBOOK.md`, seção 3 (nenhuma obrigatória,
  nenhuma secreta).

**Como é feito o deploy.** A plataforma lê o `.replit`: o build roda
`pip install -r requirements.txt`, e a execução sobe `streamlit run app/app.py` na porta 8501,
sem observador de arquivos. O código só muda pelo GitHub, por PR com revisão e CI. No
Replit, o PO traz a `main`, roda a auditoria dos artefatos e os testes, confere a mudança no
editor e só então republica com a mesma configuração (Reserved VM compartilhada,
monitoramento ligado, análises e widget de feedback desligados). Depois, valida o health,
abre as quatro páginas, dispara o monitor à mão e registra a republicação em
`docs/deploy/replit.md`. A republicação leva cerca de 3 min do clique ao app no ar, e o
rollback é a volta a uma tag anterior seguida de auditoria e nova publicação
(`RUNBOOK.md`, seção 10).

![Print 01: publicação ao vivo, região, máquina e histórico de publicações](../../docs/deploy/evidencias/painel-2026-11-30/01-publicacao-visao-geral.jpg)

![Print 13: consulta de controle de ponta a ponta (81,4%, rodapé com c212a7f)](../../docs/deploy/evidencias/painel-2026-11-30/13-app-inicio-visao-simples.jpg)

![Print 14: visão técnica da mesma consulta, com o histograma da distribuição das notas](../../docs/deploy/evidencias/painel-2026-11-30/14-app-inicio-visao-tecnica.jpg)

![Print 16: visão simples do recorte territorial, com as barras de SC, Sul e Brasil](../../docs/deploy/evidencias/painel-2026-11-30/16-app-territorial-barras.jpg)

**Leitura dos prints 13 a 16.** O print 13 é a consulta de controle na página Início
(Matemática, 2022, nota 650: acima de 81,4% dos participantes), com o rodapé mostrando o
commit `c212a7f`, o mesmo da v1.0.1. O print 14 mostra a visão técnica da mesma consulta,
com o histograma da distribuição das notas e a posição da nota digitada. O print 15 é a
consulta representativa do item 9, e o print 16 mostra a visão simples do Recorte
territorial, com as barras de SC, Sul e Brasil. Juntos, comprovam que o caminho completo
funciona pelo link público: formulário, leitura dos artefatos no backend, cálculo e
resultado na tela.

### Item 14. Arquitetura final, provedor, modelo de serviço e alternativas

O item pede um diagrama final único do ambiente implantado, com entrada e proxy, backend,
armazenamento, segurança e monitoramento, além da justificativa do provedor e do modelo de
serviço, das alternativas descartadas e dos riscos técnicos (Incrementos 1 e 7). No
diagrama, cada parte aparece assim: a **entrada** é o proxy do Replit com TLS; o
**backend** é o processo do Streamlit na Reserved VM; o **armazenamento** são os artefatos
Parquet no projeto privado; a **segurança** está no HTTPS, nos artefatos fora do Git e do
servidor de estáticos e na conta com um só membro; e o **monitoramento** são os alertas
nativos do Replit e o monitor no GitHub Actions.

O diagrama final está no início do documento.

| Decisão | Escolha | Por quê | Alternativas descartadas |
| --- | --- | --- | --- |
| Provedor | Replit (nuvem pública) | Aceita os artefatos fora do Git num projeto privado (R1); a assinatura Core do PO cobre o custo | Streamlit Community Cloud e Hugging Face Spaces (publicam do repositório e exporiam os artefatos); Azure (configuração e custo) |
| Modelo de serviço | **PaaS** | App sem estado que lê 12,6 MB; nada de sistema operacional para administrar | IaaS (VM com Docker, Aula 5): exige SO, TLS e atualizações. Serverless: o Streamlit precisa de WebSocket longo e cache em memória |
| Tipo de publicação | **Reserved VM compartilhada** | Sem partida a frio: o cache fica carregado | Autoscale (primeira visita lenta); VM dedicada (cerca de US$ 35) |
| Região | South America | Perto dos usuários | — |

**Riscos técnicos:** memória (DL-12), dependência da conta do PO, exposição de artefatos
(mitigada pelo monitor), custo inesperado (item 7) e primeira visita lenta em rede fraca.

| Risco | Probabilidade | Impacto | Tratamento |
| --- | --- | --- | --- |
| Falta de memória | Média, com tráfego atípico | App reinicia (minutos fora) | DL-12 |
| Dependência da conta pessoal do PO | Baixa até a avaliação | Alto | Ponto único 3 (item 8) |
| Exposição de artefatos | Baixa | Alto (ADR-001) | Monitor com 25 sondagens; artefatos fora do Git e do servidor de estáticos |
| Custo inesperado | Baixa | Baixo a médio | Item 7 e `custos.md`, seção 3 |
| Primeira visita lenta | Alta em rede fraca | Médio | Front-end do Streamlit sem compressão (cerca de 9 MB na primeira visita); avaliar na v1.1 |

A escolha do PaaS foi a de menor esforço de operação que ainda respeita a R1. Uma VM com
Docker (IaaS) daria mais controle, como mostrou o laboratório da Aula 5, mas obrigaria a
equipe a manter sistema operacional, certificados e atualizações; o serverless não combina
com o Streamlit, que mantém uma conexão WebSocket longa e o cache em memória. Entre os PaaS
avaliados, só o Replit aceitou os artefatos fora do Git num projeto privado. Detalhes em
`arquitetura-final.md`.

### Item 15. Camadas de dados

O item pede o diagrama e a documentação das camadas raw, processed, analytics e app, com o
serviço de armazenamento, a volumetria, a política de retenção, o controle de acesso e o
custo de persistência (Incrementos 3 e 7).

![Camadas de dados do Radar ENEM: raw, processed, analytics e app](diagrama-dados.svg)

| Camada | No Radar ENEM | Volume | Onde | Acesso | Retenção | Custo |
| --- | --- | --- | --- | --- | --- | --- |
| raw | Microdados do INEP, 2019 a 2022 | 2,40 GB (zip); 7,51 GB (CSV) | Computadores da equipe | Só o ETL | Hash dos zips em `data/raw/hashes.sha256` | Zero |
| processed | TRUSTED: Parquet ZSTD por edição | 374,3 MB | Computadores da equipe | Só o pipeline | Reproduzível a partir da RAW | Zero |
| analytics | 5 artefatos agregados, com piso de grupo | 12,6 MB | Projeto privado do Replit e cópia com o PO | Só o backend | Troca só por nova publicação, com hash conferido | US$ 0,00 (print 08) |
| app | Streamlit | Nada persistido | VM do Replit | Público, HTTPS | Nada é guardado (R6) | Parte da VM |

A arquitetura de dados reduz ao mínimo o que vai para a nuvem: dos 7,51 GB de CSV da RAW,
só os 12,6 MB de artefatos agregados chegam ao Replit, menos de 0,2% do volume original, e só
depois de aplicado o piso de grupo. As camadas grandes ficam nos computadores da equipe e
podem ser refeitas a partir dos microdados públicos do INEP, cuja integridade é conferida
pelo hash dos zips; a TRUSTED ainda traz um manifesto com `run_id`, commit e contagens. Por
isso o custo de persistência na nuvem é zero no ciclo (print 08) e o backup se resume à cópia
dos cinco artefatos.

**Evidências:** relatório da AV6, cap. 3; `docs/av6/nuvem.md`, seção 5;
`docs/deploy/artefatos.sha256`.

### Item 16. RUNBOOK.md

`RUNBOOK.md`, na raiz (PR #48, atualizado com o painel no PR #50), cobre o **serviço em
produção**: serviço e arquitetura, pré-requisitos, variáveis de ambiente (só nomes),
inicialização pelo `.replit`, portas, health check com os códigos de saída do monitor, logs e
métricas com os nomes das telas do Replit, alerta, "o que fazer quando cair", atualização e
rollback por tag, backup e recuperação, custos e encerramento.

| Exigência do checklist | Seção do `RUNBOOK.md` |
| --- | --- |
| Descrição do serviço | 1. Serviço |
| Pré-requisitos | 2. Pré-requisitos |
| Variáveis de ambiente, sem senhas | 3. Variáveis de ambiente |
| Comandos de inicialização | 4. Inicialização |
| Portas expostas | 5. Portas e fluxos |
| Health check | 6. Health check |
| Consulta de logs e monitoramento | 7. Logs e métricas; 8. Alerta operacional |
| Atualização e rollback | 10. Atualização e rollback |
| Backup e "o que fazer quando cair" (item 17) | 9. O que fazer quando cair; 11. Backup e recuperação |

O `RUNBOOK.md` foi escrito para quem precisa agir sem conhecer o histórico do projeto: cada
seção traz o comando ou a tela exata do Replit, e as falhas estão organizadas em sintoma,
diagnóstico e ação. Ele trata só do serviço em produção; o contêiner de laboratório da Aula 7
tem um runbook próprio (`Computação-em-Nuvem/aula07-producao/RUNBOOK.md`).

### Item 17. Backup e recuperação

O item pede o procedimento que explica como os dados são copiados e preservados e o passo a
passo para diagnosticar e restaurar a aplicação em caso de queda ou falha do serviço.

| O quê | Cópia | Como restaurar |
| --- | --- | --- |
| Código e configuração | GitHub, tags `v1.0-beta`, `v1.0` e `v1.0.1` | Importar no Replit ou `git checkout <tag>` |
| Artefatos (5 arquivos, 12,6 MB) | Cópia com o PO; SHA-256 em `docs/deploy/artefatos.sha256` | Reenviar, `auditar_artefatos.py --estrito` e republicar |
| RAW e TRUSTED | Computadores da equipe; hash dos zips | Rodar o pipeline |
| Dados do usuário | Não existem (R6) | Não se aplica |

**Restauração testada (Aula 8, 29/11/2026):** o artefato territorial foi apagado, o app mostrou
"Artefato do módulo ausente", o arquivo foi restaurado e os hashes conferiram; a página voltou
sem alertas. **RPO** zero; **RTO** estimado de 30 a 60 min para recriar do zero (DL-10), e a
republicação medida leva cerca de 3 min. Passo a passo de queda e falha de serviço:
`RUNBOOK.md`, seções 9 e 11.

O RTO de recriação não foi medido por decisão do PO (DL-10): medir exigiria apagar o projeto
às vésperas da entrega. O tempo medido é o da republicação.

**O que fazer quando cair.** A regra da Aula 13 orienta o procedimento: investigar antes de
reiniciar, porque um reinício às cegas esconde a causa e a falha volta no próximo acesso. No
`RUNBOOK.md`, seção 9: se o app caiu depois de uma publicação nova e o log mostra erro do
app, a ação é o rollback por tag; se o processo encerrou com a memória no teto, reiniciar,
aquecer e aplicar a DL-12; se a página mostra "Artefato do módulo ausente", restaurar os
artefatos e republicar, porque a publicação é uma cópia congelada do projeto; e se o monitor
sair com código 2 (artefato exposto), tirar a publicação do ar imediatamente, avisar a
equipe, corrigir por PR e só então republicar. Cada incidente é registrado com a hora da
detecção, a causa, a ação e a hora da volta.

### Item 18. Limpeza de recursos ociosos

O item pede a declaração, com captura do painel ou lista dos recursos ativos, de que
instâncias de teste, volumes soltos e serviços sem uso foram desligados ou removidos.

| Recurso | Situação | Evidência |
| --- | --- | --- |
| Publicação do Radar ENEM | **Ativa e necessária** até o fim da avaliação (DL-11) | Prints 01 e 09 |
| Ambiente de desenvolvimento do projeto | Parado; 0 hora de computação de desenvolvimento no ciclo | Print 08 |
| Banco, armazenamento de objetos, domínio próprio, segredos | **Não criados** | Prints 03 e 08 |
| Publicação "Neo Trajetória" | Outro projeto do PO, fora do escopo; divide a mesma conta | Print 09 |
| Laboratórios locais das Aulas 9 e 11: contêiner e volume `radar-enem-pg`; contêineres `radar-proxy`, `radar-backend` e `radar-db` (execução de 05/11), com o volume anônimo e as duas redes | **Removidos** em 30/11/2026. O volume `radar-db-dados`, de outra atividade anterior à disciplina, foi mantido | `limpeza.md`, seção 2; `evidencias/03-limpeza-laboratorios.txt` |

Na conta, o único recurso cobrado do Radar ENEM é a VM da publicação; não há recurso ocioso
do projeto na nuvem. Os laboratórios das Aulas 5 a 13 rodaram nos computadores da equipe,
nunca numa conta de nuvem paga, e foram desligados ao fim de cada aula. O inventário de 30/11
(`docker ps -a`, `docker volume ls` e `docker network ls`) achou só sobras das Aulas 9 e 11,
removidas com os comandos registrados, um a um, em `evidencias/03-limpeza-laboratorios.txt`.

No repositório, 35 das 37 branches já estavam integradas à `main` em 30/11. A exclusão delas
não perde nenhum commit, porque as versões ficam nas tags e no histórico dos PRs, e é feita
depois do merge da entrega final (`limpeza.md`, seção 3). O encerramento depois da avaliação
(parar a publicação, desativar o workflow do monitor e registrar numa DL) está no
`RUNBOOK.md`, seção 12.

![Print 09: custo por projeto na conta, com o Radar ENEM como único recurso do projeto](../../docs/deploy/evidencias/painel-2026-11-30/09-uso-por-projeto.jpg)

---

## Contribuição individual e versões

Histórico do GitHub em 30/11/2026 (`main`, sem commits de merge; PRs integrados de #1 a #50;
dados de 30/11; PRs a partir do #51 não entram na contagem). A equipe
trabalha com revisão em PR por outro integrante (Plano de Trabalho), então a revisão aparece
ao lado da autoria.

Como a `main` só aceita PR aprovado por outro integrante, cada entrega passou por duas
pessoas: a coluna de PRs mostra a autoria, e a de aprovações, a revisão. As camadas de
infraestrutura de cada integrante estão na tabela de identificação, no início do documento.

| Integrante | Commits na `main` | PRs integrados (autor) | Aprovações dadas |
| --- | --- | --- | --- |
| Samuel Silva de Rezende | 102 | 20 | 14 |
| Vinícius Joacir dos Anjos | 44 | 17 | 19 |
| Guilherme da Silva Anselmo | 31 | 7 | 2 |

| Incremento | Tema | Versão ou PR | Evidência |
| --- | --- | --- | --- |
| 1 | Arquitetura e custos | DL-06 (PR #16); `nuvem.md` (PR #33); Aula 4 (PR #44); arquitetura e custos (PR #50) | Diagrama, alternativas, custo real |
| 2 | Implantação inicial | Tag `v1.0-beta` (`eb695db`, PR #37) | URL pública, `docs/deploy/replit.md` |
| 3 | Armazenamento | `nuvem.md`, seção 5; Aula 8 (PR #44); `RUNBOOK.md`, seção 11 (PR #48) | Camadas, backup testado |
| 4 | Redes e segurança | DL-09; Aulas 11 a 13 (PR #44); ruleset (issue #47); credenciais e IAM (PR #50) | Portas, gitleaks, matriz IAM |
| 5 | Monitoramento e custos | Monitor (PR #39, `v1.0`); três estados (PR #46, `v1.0.1`); `RUNBOOK.md` (PR #48); painel (PR #50) | Actions, alertas, Billing |
| 6 | Desempenho e cache | Cache sem cópia (PR #39, `v1.0`); antes (PR #45); depois (PR #49) | Antes × depois no link público |
| 7 | Produção e defesa | Tag `v1.0.1` (`c212a7f`); DL-11 e DL-12 (PR #50); este PDF | URL, runbook, PDF final |

## Conferência final do checklist

| Exigência | Situação |
| --- | --- |
| Repositório único, versões identificáveis, configuração, `Dockerfile` e `RUNBOOK.md` | Atendido |
| Sem credenciais expostas | Atendido nas branches e tags; resíduo nos PRs fechados #41 e #42 declarado (item 3) |
| Tabela de contribuição com camada e referência direta aos commits | Atendido (identificação da equipe) |
| Evidências autossuficientes no PDF | Atendido |
| URL e health check testados fora da rede da equipe e ativos para a validação | GitHub Actions e computador da equipe; publicação mantida pela DL-11 |

## Considerações finais

O ambiente do Radar ENEM foi desenhado a partir de duas regras do produto, artefatos fora do
Git (R1) e nada gravado do usuário (R6), e de uma restrição do contexto: um projeto
acadêmico, com custo adicional zero para a equipe. O resultado é um PaaS simples, com uma VM,
uma única porta pública e nenhum segredo, observado de dentro pelo Replit e de fora pelo
GitHub Actions.

Os três blocos do checklist mostram esse ambiente por ângulos diferentes. No Bloco 1, a
entrada se resume a uma porta pública (443); os artefatos estão protegidos em quatro camadas
e são procurados por 25 sondagens a cada execução do monitor; o histórico do repositório não
tem credencial real, e o único incidente, as senhas de laboratório do PR #41, foi tratado e
registrado com transparência; a matriz de acesso segue o menor privilégio; a operação é
observada pelo painel do Replit e pelo monitor externo, com alerta ativo; e o custo real do
ciclo é de US$ 7,27. No Bloco 2, os seis pontos únicos de falha estão mapeados no diagrama,
cada um com a sua análise de custo × benefício, e o experimento antes × depois, feito no
próprio link público, reduziu em 45% o tempo do clique até o resultado na consulta
representativa, na mesma VM e com o mesmo custo. No Bloco 3, o link funciona de ponta a
ponta, o deploy e o rollback estão documentados, menos de 0,2% do volume de dados chega à
nuvem, o `RUNBOOK.md` cobre a operação, o backup tem restauração testada e os recursos de
laboratório foram removidos.

As escolhas têm custo conhecido (cerca de US$ 15 por mês, coberto pelos créditos do plano do
PO) e riscos declarados: a memória perto do limite, a dependência da conta do PO e o resíduo
das senhas de laboratório nos PRs fechados. O experimento de desempenho mostrou que a
melhoria certa estava no código, e não na máquina, e deixou o próximo passo definido: na
v1.1, compactar os artefatos em memória e comprimir os estáticos, antes de qualquer troca de
máquina. Depois da avaliação, o encerramento segue a DL-11 e o `RUNBOOK.md`, seção 12.

Três lições ficam para a equipe. A primeira é que privacidade e infraestrutura não se
separam: a regra de manter os artefatos fora do Git decidiu o provedor, descartou as camadas
gratuitas previstas na AV1 e deu origem ao monitor de exposição. A segunda é medir antes de
escalar: a VM dedicada era a alternativa de força para a lentidão, e a medição mostrou que o
ganho estava no cache, sem custo novo. A terceira é que a revisão em par também é barreira de
segurança: as senhas do PR #41 foram encontradas na revisão, antes do merge, e a proteção da
`main` torna essa revisão obrigatória para todos, inclusive para o dono do repositório.

O trabalho foi dividido por camada, com revisão cruzada em todos os PRs: Samuel cuidou da
hospedagem e da operação no Replit, do monitor, dos custos e do IAM da conta; Vinícius, das
camadas de dados, dos laboratórios das aulas, das medições de desempenho e do `RUNBOOK.md`; e
Guilherme, do front-end, do servidor de estáticos e da administração do repositório.
