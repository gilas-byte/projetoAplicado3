# Computação em Nuvem: entrega final do Radar ENEM

Checklist Unificado de Entrega Final (Av2, Trabalho Prático Incremental, e Av3, Portfólio EaD).
Disciplina de Computação em Nuvem, Prof. Felipe Sovernigo. Situação conferida em 30/11/2026.

## Identificação da equipe

| Campo | Preenchimento |
| --- | --- |
| **Equipe / Grupo** | Equipe A, Projeto Aplicado III (4ª fase CDIA, SENAI/SC) |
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

---

## Bloco 1: segurança, redes e observabilidade

### Item 1. Segregação de rede e portas mínimas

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

**Laboratório (não implantado).** A Aula 11 separou o app em duas redes Docker, com o banco
sem porta publicada; a Aula 13 confirmou por varredura que só a porta do proxy ficava aberta
e que o banco era inalcançável a partir da DMZ. É a referência caso o app saia do PaaS.

**Evidências:** `arquitetura-final.md`, seção 1; `RUNBOOK.md`, seção 5; `.replit`;
`.streamlit/config.toml`; `Computação-em-Nuvem/aula13-blindagem/captura-2-portas.png`.

### Item 2. Isolamento de dados e banco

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

![Print 03: configurações da publicação, com análises, widget de feedback e "corrigir automaticamente" desligados](../../docs/deploy/evidencias/painel-2026-11-30/03-publicacao-configuracoes-b.jpg)

**Evidências:** `.gitignore`; `.dockerignore`; `scripts/checar_saude.py`; aba Actions;
`evidencias/04` e `05`; DL-09.

### Item 3. Zero credenciais no repositório (e a regra eliminatória)

| Verificação | Resultado |
| --- | --- |
| gitleaks em todo o histórico das 37 branches e 6 tags (150 commits), com as regras padrão e uma regra extra para atribuição de senha (`gitleaks-radar.toml`) | 12 achados, **todos falsos positivos** classificados um a um (senha propositalmente errada, variável do psql, impressão digital pública de chave GPG, chave de exemplo da AWS) |
| Valor exato das três senhas de laboratório do PR #41 em todas as branches e tags | **0 ocorrências** |
| Padrões de chave do GitHub, da OpenAI, da AWS e de chave privada | 0 credenciais reais |
| `.env`, `.env.*` e `.streamlit/secrets.toml` | No `.gitignore`, nenhum versionado; `.env.example` só com nomes |
| Segredos do app em produção | **Nenhum**: as únicas variáveis são caminhos de arquivo (`RADAR_DIST_*`) |
| Barreira para segredos novos | Gancho de pre-commit com gitleaks (Aula 13) |

**Incidente tratado: senhas de laboratório no PR #41.**

| Campo | Registro |
| --- | --- |
| O que vazou | Três senhas de laboratório Docker local, copiadas dos roteiros das Aulas 9 e 11. Nenhuma valia fora de contêineres locais e descartáveis; o Radar ENEM publicado não tem banco, login nem senha |
| Detecção | 29/11/2026, na revisão do PR #41, antes do merge |
| Correção | Conteúdo refeito numa branch limpa, com as senhas lidas do ambiente (PR #44); PRs #41 e #42 fechados e branches antigas apagadas |
| Resíduo | O GitHub mantém `refs/pull/41/head` e `refs/pull/42/head`, e a aba "Files changed" desses PRs fechados ainda mostra os valores. Só o GitHub Support remove essas referências; como as senhas não valem em lugar nenhum, a mitigação adotada é a invalidação |
| Prevenção | `main` protegida (PR, aprovação e CI), varredura com a regra de senha antes de cada entrega e roteiros com `${VARIAVEL}` no lugar do valor |

**Evidências:** `seguranca-credenciais.md`; `evidencias/01-gitleaks-historico.txt`;
`evidencias/02-varredura-senhas-laboratorio.txt`; `gitleaks-radar.toml`; PR #44.

### Item 4. IAM, matriz de permissões e plano de correção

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

**Evidências:** `iam.md`; issue #47; prints 12, 17, 18 e 19.

### Item 5. Logs, métricas e registro de falha

**Logs da publicação** (print 04): a aba Registros mostra os `healthcheck failed` durante a
partida e o `Uvicorn server started` quando o servidor fica pronto. Na republicação de 30/11,
nenhum `Traceback`, `Exception`, `Killed` ou OOM.

![Print 04: registros da publicação, com as falhas de health da partida e o servidor iniciado](../../docs/deploy/evidencias/painel-2026-11-30/04-publicacao-registros.jpg)

**Métricas da VM e das requisições** (prints 05 e 06): status HTTP nas últimas 24 h,
histograma de duração das requisições, CPU em torno de 8% (picos na partida) e memória em
cerca de 1.890 MiB de 2 GiB, estável (DL-12, item 12). **Rede:** o tráfego de dados da
publicação somou 3,36 GiB no ciclo de cobrança (print 08; item 7).

![Print 05: status HTTP em 24 h e duração das requisições na semana](../../docs/deploy/evidencias/painel-2026-11-30/05-monitoramento-http-latencia.jpg)

![Print 06: CPU e memória da publicação nas últimas 6 horas](../../docs/deploy/evidencias/painel-2026-11-30/06-monitoramento-cpu-memoria-6h.jpg)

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

| Campo | **Ativo** | **Proposta** (Aula 13) |
| --- | --- | --- |
| Métrica | Tempo de atividade e monitoramento nativos do Replit; health, página e 25 sondagens de privacidade pelo monitor externo | Health sintético a cada 30 s; evento de OOM; memória em relação aos 2 GiB |
| Limiar | Replit: app fora do ar; monitor: qualquer falha numa execução (a cada 3 h) | **Crítico:** 2 falhas seguidas do health (1 min) ou qualquer OOM. **Aviso:** memória acima de 1.950 MiB (cerca de 95%) por 5 min ou qualquer reinício por falta de memória; o uso normal da v1.0.1 é de cerca de 92% (DL-12) |
| Notificação | E-mail do Replit ao PO (ligado, print 02) e e-mail do GitHub | Igual, com checagem de 30 s |
| Impacto | Página em branco ou "Connecting"; quem estava numa consulta perde o resultado | Igual |
| Ação | `RUNBOOK.md`, seção 9: investigar antes de reiniciar; rollback por tag se a causa for o código; tirar do ar se houver artefato exposto | Igual |

![Print 02: e-mail de tempo de atividade e alertas de monitoramento ligados na publicação](../../docs/deploy/evidencias/painel-2026-11-30/02-publicacao-configuracoes-a.jpg)

**Limitação do monitor externo:** o GitHub atrasa ou pula execuções agendadas (17 execuções
de 25/11 a 30/11, menos da metade das previstas). Os alertas nativos do Replit cobrem esse
intervalo, e o monitor é disparado à mão depois de cada publicação.

### Item 7. Custos, riscos de cobrança e contenção

Planilha: `custos.tsv`. Valores reais do painel de Uso (ciclo de 06/11 a 05/12/2026).

| Item | Real no ciclo | Mês cheio (projeção) |
| --- | --- | --- |
| VM sempre ativa (0,5 vCPU, 2 GiB), US$ 0,0208 por hora | US$ 5,57 (267,88 h, desde 19/11) | US$ 15,18 (730 h) |
| Agent do Replit | US$ 1,53 | US$ 0 a 2 |
| Tráfego, US$ 0,05 por GiB | US$ 0,17 (3,36 GiB) | cerca de US$ 0,25 |
| Armazenamento | US$ 0,00 | US$ 0,00 |
| **Total do Radar ENEM** | **US$ 7,27** | **cerca de US$ 15,4 a 17,4** |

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

![Print 10: plano Replit Core (preço de tabela US$ 20 por mês) com a recarga automática desativada; dígitos do cartão cobertos](../../docs/deploy/evidencias/painel-2026-11-30/10-faturamento-plano.jpg)

![Print 11: recibos do plano: US$ 10,00 pagos por mês, com o desconto de estudante](../../docs/deploy/evidencias/painel-2026-11-30/11-faturamento-recibos.jpg)

**Evidências:** `custos.md`; `custos.tsv`; prints 07 a 11; DL-11.

---

## Bloco 2: disponibilidade e desempenho

### Item 8. Pontos únicos de falha

Números do diagrama final.

| # | Ponto único | Impacto | Mitigação atual | Mitigação possível | Custo × benefício |
| --- | --- | --- | --- | --- | --- |
| 1 | **VM única** | App fora do ar até reiniciar | Replit reinicia o processo; alertas por e-mail; republicação em cerca de 3 min | Duas réplicas com balanceamento de carga | Não compensa: app sem estado, acesso esporádico; dobraria o custo para ganhar minutos |
| 2 | **Região única**, sem zonas de disponibilidade | Falha regional derruba o app | RTO de recriação de 30 a 60 min | Segunda região ou zona | Não compensa no escopo: risco baixo e nenhum dado de usuário a perder |
| 3 | **Conta única do PO no Replit** | Perda da conta ou fim da assinatura derruba a operação | Recriação documentada no GitHub; senha exclusiva | Segundo administrador ou conta institucional | Baixo custo, alto benefício: recomendado se o projeto continuar |
| 4 | **Artefatos num só projeto** | Arquivo corrompido quebra as consultas | Cópia de referência, hash conferido, restauração testada | Armazenamento de objetos com versionamento | Não compensa: mudam no máximo uma vez por edição do ENEM |
| 5 | **Monitor externo a cada 3 h** | Queda percebida com atraso | Alertas nativos do Replit cobrem o intervalo | Checagem de 30 s externa | Os alertas do Replit já fecham a lacuna sem custo |
| 6 | **Memória perto do limite** (~1,9 GiB de 2 GiB) | Reinício por OOM com tráfego atípico | Uso estável; gatilho de ação na DL-12 | Compactar os artefatos (v1.1) ou VM dedicada | Compactar custa só desenvolvimento; a VM dedicada mais que dobra o custo |

### Item 9. Consulta representativa

**Recorte territorial, Matemática, edição 2022, nota 650, UF SC.** É a rota mais pesada (o
maior artefato, com cerca de 2,2 milhões de linhas carregadas na primeira abertura) e a que
mais sofria com a cópia do cache. Calcula o percentil na UF, na região e no Brasil, com a
probabilidade de superioridade. Resultado esperado: SC 76,4%, Sul 77,8%, Brasil 81,4%.
Consulta de controle: página Início, mesma nota, **81,4%** (relatório da AV6, seção 4.3).

![Print 15: consulta representativa no link público (SC 76,4%, Sul 77,8%, Brasil 81,4%)](../../docs/deploy/evidencias/painel-2026-11-30/15-app-territorial-resultado.jpg)

### Item 10. Medição de linha de base (antes)

`scripts/medir_producao.py` (Playwright 1.60, Chromium 148), de fora do Replit, pelo link
público, **5 execuções por consulta**, cada uma numa sessão nova, cache frio. Mede a abertura
até o formulário ficar utilizável, o clique até o resultado e o valor exibido.

- **Quando:** 29/11/2026, 23:17, antes de qualquer republicação.
- **Versão:** código do PR #38 (rodapé `f2d6a92`), artefatos com `st.cache_data`.
- **Resultado:** territorial com 18,0 s na primeira abertura e 1,82 s de p50 do clique ao
  resultado; todas as execuções com o valor esperado.
- **Arquivo:** `docs/deploy/medicoes/producao-antes-2026-11-29.json` e capturas.

### Item 11. Melhoria técnica aplicada

**Artefatos em `st.cache_resource` no lugar de `st.cache_data`** (commit `f9201ab`, PR #39).
O `st.cache_data` devolve uma cópia do objeto a cada execução da página (até 37 MB por clique
no territorial). O `st.cache_resource` devolve o mesmo objeto, congelado (`congelar()` em
`app/ui.py`) para não ser alterado. No teste local, a página territorial caiu de **611 ms para
23 ms** por execução. A publicação também passou a rodar sem observador de arquivos. Foi para
produção em 30/11/2026 (v1.0 e, em seguida, v1.0.1).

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

---

## Bloco 3: base arquitetural, persistência e produção

### Item 13. URL pública, funcionamento de ponta a ponta e deploy

- **URL:** <https://radarenem-projetoaplicado3-kirasapiens.replit.app>, no ar desde
  19/11/2026, hoje com a v1.0.1 (print 01: publicação **Ao vivo**, South America,
  0,5 vCPU / 2 GiB, compartilhamento público).
- **Checagem de 30/11/2026, 10:05, de fora do Replit:** `checar_saude.py --vezes 20` com saída
  0, health 20 de 20, página 20 de 20 e nenhum artefato exposto.
- **Hospedagem e deploy:** `RUNBOOK.md` (seções 1 a 4 e 10) e `docs/deploy/replit.md`, com o
  registro de cada republicação.
- **Variáveis de ambiente:** `.env.example` e `RUNBOOK.md`, seção 3 (nenhuma obrigatória,
  nenhuma secreta).

![Print 01: publicação ao vivo, região, máquina e histórico de publicações](../../docs/deploy/evidencias/painel-2026-11-30/01-publicacao-visao-geral.jpg)

![Print 13: consulta de controle de ponta a ponta (81,4%, rodapé com c212a7f)](../../docs/deploy/evidencias/painel-2026-11-30/13-app-inicio-visao-simples.jpg)

![Print 14: visão técnica da mesma consulta, com o histograma da distribuição das notas](../../docs/deploy/evidencias/painel-2026-11-30/14-app-inicio-visao-tecnica.jpg)

![Print 16: visão simples do recorte territorial, com as barras de SC, Sul e Brasil](../../docs/deploy/evidencias/painel-2026-11-30/16-app-territorial-barras.jpg)

### Item 14. Arquitetura final, provedor, modelo de serviço e alternativas

O diagrama final está no início do documento.

| Decisão | Escolha | Por quê | Alternativas descartadas |
| --- | --- | --- | --- |
| Provedor | Replit (nuvem pública) | Aceita os artefatos fora do Git num projeto privado (R1); a assinatura Core do PO cobre o custo | Streamlit Community Cloud e Hugging Face Spaces (publicam do repositório e exporiam os artefatos); Azure (configuração e custo) |
| Modelo de serviço | **PaaS** | App sem estado que lê 12,6 MB; nada de sistema operacional para administrar | IaaS (VM com Docker, Aula 5): exige SO, TLS e atualizações. Serverless: o Streamlit precisa de WebSocket longo e cache em memória |
| Tipo de publicação | **Reserved VM compartilhada** | Sem partida a frio: o cache fica carregado | Autoscale (primeira visita lenta); VM dedicada (cerca de US$ 35) |
| Região | South America | Perto dos usuários | — |

**Riscos técnicos:** memória (DL-12), dependência da conta do PO, exposição de artefatos
(mitigada pelo monitor), custo inesperado (item 7) e primeira visita lenta em rede fraca.

### Item 15. Camadas de dados

![Camadas de dados do Radar ENEM: raw, processed, analytics e app](diagrama-dados.svg)

| Camada | No Radar ENEM | Volume | Onde | Acesso | Retenção | Custo |
| --- | --- | --- | --- | --- | --- | --- |
| raw | Microdados do INEP, 2019 a 2022 | 2,40 GB (zip); 7,51 GB (CSV) | Computadores da equipe | Só o ETL | Hash dos zips em `data/raw/hashes.sha256` | Zero |
| processed | TRUSTED: Parquet ZSTD por edição | 374,3 MB | Computadores da equipe | Só o pipeline | Reproduzível a partir da RAW | Zero |
| analytics | 5 artefatos agregados, com piso de grupo | 12,6 MB | Projeto privado do Replit e cópia com o PO | Só o backend | Troca só por nova publicação, com hash conferido | US$ 0,00 (print 08) |
| app | Streamlit | Nada persistido | VM do Replit | Público, HTTPS | Nada é guardado (R6) | Parte da VM |

**Evidências:** relatório da AV6, cap. 3; `docs/av6/nuvem.md`, seção 5;
`docs/deploy/artefatos.sha256`.

### Item 16. RUNBOOK.md

`RUNBOOK.md`, na raiz (PR #48, atualizado com o painel no PR #50), cobre o **serviço em
produção**: serviço e arquitetura, pré-requisitos, variáveis de ambiente (só nomes),
inicialização pelo `.replit`, portas, health check com os códigos de saída do monitor, logs e
métricas com os nomes das telas do Replit, alerta, "o que fazer quando cair", atualização e
rollback por tag, backup e recuperação, custos e encerramento.

### Item 17. Backup e recuperação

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

### Item 18. Limpeza de recursos ociosos

| Recurso | Situação | Evidência |
| --- | --- | --- |
| Publicação do Radar ENEM | **Ativa e necessária** até o fim da avaliação (DL-11) | Prints 01 e 09 |
| Ambiente de desenvolvimento do projeto | Parado; 0 hora de computação de desenvolvimento no ciclo | Print 08 |
| Banco, armazenamento de objetos, domínio próprio, segredos | **Não criados** | Prints 03 e 08 |
| Publicação "Neo Trajetória" | Outro projeto do PO, fora do escopo; divide a mesma conta | Print 09 |
| Laboratórios locais das Aulas 9 e 11: contêiner e volume `radar-enem-pg`; contêineres `radar-proxy`, `radar-backend` e `radar-db` (execução de 05/11), com o volume anônimo e as duas redes | **Removidos** em 30/11/2026. O volume `radar-db-dados`, de outra atividade anterior à disciplina, foi mantido | `limpeza.md`, seção 2; `evidencias/03-limpeza-laboratorios.txt` |

![Print 09: custo por projeto na conta, com o Radar ENEM como único recurso do projeto](../../docs/deploy/evidencias/painel-2026-11-30/09-uso-por-projeto.jpg)

---

## Contribuição individual e versões

Histórico do GitHub em 30/11/2026 (`main`, sem commits de merge; PRs integrados de #1 a #50;
dados de 30/11; PRs a partir do #51 não entram na contagem). A equipe
trabalha com revisão em PR por outro integrante (Plano de Trabalho), então a revisão aparece
ao lado da autoria.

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
