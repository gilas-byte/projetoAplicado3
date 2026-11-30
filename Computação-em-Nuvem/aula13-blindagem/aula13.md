# Aula 13: Operação Blindagem e War Room (Radar ENEM)

Roteiro prático das Aulas 13 e 15 de Computação em Nuvem (Prof. Felipe Sovernigo): segurança,
IAM, gestão de segredos, observabilidade, resposta a incidentes e FinOps. Bloco 1 do Checklist
Unificado, itens 1 a 7 (EaD 4 e EaD 5).

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

Execução em 29/11/2026, no repositório do Radar ENEM (branch `atividades-computacao-em-nuvem`).
A Fase 2 usou a contingência prevista no roteiro: o contêiner local do Radar ENEM, atrás do
proxy das Aulas 11 e 13, para não gerar carga nem quedas no link público. Ambiente: notebook
com Intel Core i5-9300H (8 threads) e 15 GiB, Docker 29.1.3, gitleaks 8.30.1, imagem
`radar-enem-app:v3`.

Todos os passos estão em scripts (`fase1.sh`, `fase2_carga.sh`, `sabotar.sh`, `registrar.sh`),
e as saídas completas estão em `evidencias/`. As capturas de terminal foram geradas a partir
dessas saídas, sem edição do conteúdo.

## Placar

| Item | Desafio | Resultado |
| --- | --- | --- |
| 3. Segredos | 1.1 | Histórico limpo (134 commits): uma ocorrência, falso positivo justificado. Barreira pre-commit ativa e testada. `.env.example` só com nomes |
| 1 e 2. Portas e camadas | 1.2 | Banco do Radar sem porta publicada, em rede interna, BLOQUEADO a partir da DMZ. Imagem sem credencial |
| 4. Menor privilégio | 1.3 | Matriz IAM, regra de Deny e auditoria de rotas. Uma rota interna exposta (`/_stcore/metrics`) foi protegida no proxy |
| 5. Observabilidade | 2.1 | Repouso × carga medido. Distribuição 2xx/4xx e p95 registrados. Logs de acesso e de erro coletados |
| 5 e 6. Incidente e alerta | 2.2 | Falha sorteada às cegas, diagnosticada como OOM e recuperada. MTTR de 61 s. Alerta especificado |
| 7. FinOps | 2.3 | Dimensionamento revisto com as métricas medidas, riscos de cobrança e alerta de orçamento |

## Fase 1: Operação Blindagem

### Desafio 1.1: caça às chaves e prova de fogo

**Histórico Git.** O gitleaks, rodando via Docker, varreu os 134 commits que têm alterações
próprias. O repositório tem 188 commits ao todo; os de merge não trazem conteúdo novo.
Resultado: **uma ocorrência**, `generic-api-key` em
`aula07-producao/evidencias/02-03-configuracao-observabilidade.txt:44`: `GPG_KEY=7169605F...`.

É um **falso positivo**. O valor é a impressão digital da chave PGP **pública** que a imagem
oficial `python:3.12-slim` usa para conferir o download do Python. O `docker inspect` da
Aula 7 a copiou para a evidência. Por isso não há chave a revogar nem histórico a reescrever.
A ocorrência entrou no `.gitleaksignore` com o motivo escrito, e a varredura oficial ficou
limpa (`no leaks found`).

As senhas de laboratório das Aulas 9 e 11, apontadas na auditoria da Aula 12, não foram
detectadas. Ou seja, o gitleaks não substitui a revisão humana.

**Barreira automática.** O gancho `pre-commit` é versionado nesta pasta e instalado em
`.git/hooks/`. Ele roda `gitleaks protect --staged`: usa o binário local, se existir, ou a
imagem Docker. Se nenhum dos dois estiver disponível, bloqueia o commit, para não deixar um
segredo passar sem verificação.

**Prova de fogo: a chave do roteiro não é detectada.** Testamos primeiro num clone
descartável, por precaução. O commit com `AWS_SECRET=AKIAIOSFODNN7EXAMPLE` **passou**. Essa é a
chave de exemplo da documentação da AWS, e o gitleaks a ignora de propósito para não acusar
tutoriais. Seguido à risca no repositório real, o teste teria gravado o commit e dado uma
falsa sensação de proteção.

Repetimos com uma chave falsa no mesmo formato (`AKIA` + 16 caracteres sorteados), agora no
repositório real:

- o gancho encontrou `aws-access-token`;
- o commit foi abortado com código 1;
- o `HEAD` não mudou.

O teste foi limpo com o comando do roteiro. Por segurança, o script que faz a prova desfaz o
commit sozinho se ele passar.

![Varredura e barreira](captura-1-gitleaks.png)

**Variáveis.**

- `git check-ignore` confirma que `.env`, `.env.*` e `.streamlit/secrets.toml` estão
  protegidos e que o `.env.example` é a exceção, ou seja, vai para o repositório.
- O `.env.example` novo, na raiz, lista as oito variáveis que o código lê (`RADAR_DIST_*`,
  `RADAR_ANALYTICS`, `RADAR_VERSAO` e `STREAMLIT_BROWSER_SERVER_ADDRESS`), sem valores.
- O código do app não tem senha, token nem URI de banco a remover (`evidencias/03-variaveis.txt`).

### Desafio 1.2: portas, redes e camadas

![Portas e isolamento](captura-2-portas.png)

- **Portas publicadas.** Só o proxy publica porta (`127.0.0.1:8082->80`). O backend e o
  banco aparecem como `8501/tcp` e `5432/tcp`, que são portas internas, sem mapeamento.
  `docker port radar-enem-db` volta vazio.
- **Redes.** `radar-enem-rede_backend-net` tem `Internal=true` e a sub-rede `172.23.20.0/24`.
- **Teste negativo.** Do proxy, na DMZ, e de um contêiner qualquer na `frontend-net` para o
  banco: **BLOQUEADO (OK)** nos dois.
- **O teste literal do roteiro deu `ABERTO`.** `127.0.0.1:5432` respondeu, mas `docker ps
  --filter publish=5432` mostra que quem atende é `ascend-db-1`, um banco de **outro
  projeto** deste computador, publicado só em `127.0.0.1`. Não é o Radar. Registramos isso
  para mostrar que o teste por porta do hospedeiro precisa confirmar de quem é a porta.
- **Limitação conhecida (Aula 11).** O próprio hospedeiro alcança o IP interno do banco
  (`172.23.20.50:5432`, ABERTO), porque está ligado à ponte da rede interna. Na nuvem, quem
  fecha esse caminho é o grupo de segurança `SG-Dados` (Aula 12).
- **Camadas da imagem.** O `docker history` e o `docker image inspect` mostram só as
  variáveis `PATH`, `LANG`, `PYTHON_VERSION`, `PYTHON_SHA256` e `GPG_KEY`, que vêm da imagem
  oficial do Python (são o hash e a chave pública do download), e `RADAR_VERSAO=v3`. Nenhuma
  senha, token ou chave privada. O `.dockerignore` em lista de permissão (Aula 5) impede que
  `.env` e dados entrem na imagem.

### Desafio 1.3: menor privilégio e blindagem de API

**Matriz de permissões IAM.** Os responsáveis seguem os papéis registrados no projeto
(`docs/av3/README.md` e `docs/av6/relatorio/11_produto_equipe.md`) e a autoria no Git.

| Identidade / papel | Responsável | Recursos autorizados | Acesso mínimo | Negado explicitamente (Deny) |
| --- | --- | --- | --- | --- |
| Admin / Ops | Samuel Silva de Rezende (PO; publicação no Replit e workflows) | Provedor de nuvem, segredos e deploy | Gerenciar deploy e variáveis | Alterar ou apagar os dados brutos do ENEM e os artefatos publicados |
| Dev Backend | Vinícius Joacir dos Anjos e Guilherme da Silva Anselmo (motor, módulos e frontend) | Repositório GitHub e logs | Push em branch, Pull Request e leitura de logs | Acesso direto ao banco de produção e aos segredos; push direto na `main` |
| Eng. de Dados | Samuel Silva de Rezende e Vinícius Joacir dos Anjos (pipeline em `scripts/`) | Camadas raw e processed | Leitura e escrita dos datasets, só pelo pipeline | Alterar firewall, políticas IAM ou billing; publicar arquivo sem passar pelo piso de grupo (R3) |
| Auditoria / QA | Guilherme da Silva Anselmo (QA e segurança) | Logs, configurações e relatórios de varredura | Somente leitura | Qualquer escrita em dados, deploy ou IAM |
| App Service Account (`radar-backend`) | Serviço automatizado | Camada analytics | Somente leitura (`SELECT`, arquivos montados como somente leitura) | `DROP`, `DELETE`, `UPDATE` e escrita em disco |

**Como isso já vale hoje no Radar real.**

- A conta de serviço é o usuário `radar` (uid 1000), sem root, dentro do contêiner.
- Os artefatos entram por volume somente leitura, e o contêiner funciona com o sistema de
  arquivos todo somente leitura (Aula 8). A escrita em disco já está negada na prática.
- Num banco, o papel seria o `radar_leitura` da Aula 9: o `SELECT` funcionou, o `DELETE` foi
  negado e o `DROP` exigiu ser dono da tabela.

**Achados de IAM no projeto real.**

1. **A branch `main` do GitHub não tem proteção.** A API do GitHub mostra `protected:
   false` e nenhum ruleset. O repositório tem uma conta admin (a dona) e duas com escrita. O
   projeto diz que toda mudança entra por Pull Request com revisão e CI verde (AV6), mas isso
   é combinado, não imposto: qualquer conta com escrita pode dar push direto na `main`.
   **Correção, a cargo da conta admin:** regra de proteção na `main` com PR obrigatório, 1
   aprovação, CI obrigatório e push forçado proibido.
2. **O Replit roda numa única conta pessoal, a do PO** (`docs/av6/nuvem.md`). Não há como
   separar papéis ali. Mitigações: autenticação em dois fatores na conta, segredos só no
   painel de Secrets, mudanças sempre pelo GitHub e nunca editadas no Replit.
3. **Concentração de papéis.** Numa equipe de três pessoas, o PO acumula Admin/Ops e
   Engenharia de Dados. Por isso a regra de Deny abaixo vale também para quem administra: é
   ela que impede que um único descuido apague os dados.

**Regra do Deny explícito.** Associada ao grupo de desenvolvedores e também ao de
administradores, sem exceção. Num provedor como a AWS, um Deny explícito vence qualquer
Allow, até o de uma permissão ampla:

```
{"Version": "2012-10-17", "Statement": [{
  "Sid": "NinguemApagaDadosDoRadar", "Effect": "Deny",
  "Action": ["rds:DeleteDBInstance", "rds:DeleteDBCluster", "rds:DeleteDBSnapshot",
             "s3:DeleteBucket", "s3:DeleteObject", "s3:DeleteObjectVersion",
             "s3:PutBucketVersioning", "s3:PutLifecycleConfiguration"],
  "Resource": ["arn:aws:rds:*:*:db:radar-enem-*", "arn:aws:rds:*:*:snapshot:radar-enem-*",
               "arn:aws:s3:::radar-enem-processed", "arn:aws:s3:::radar-enem-processed/*"]
}]}
```

A regra nega também desligar o versionamento e trocar o ciclo de vida do bucket. Sem isso,
daria para apagar os dados por um caminho indireto: suspender o versionamento e criar uma
regra de expiração.

**Auditoria anti-BOLA (OWASP API1).** Não há rota de depuração, exportação bruta nem
administração criada pelo app: o código não tem `download_button`, `file_uploader` nem
parâmetros de URL. O próprio Streamlit 1.66 publica algumas rotas sem autenticação, e uma
delas expunha contadores de sessões ativas (`/_stcore/metrics`). Ela foi bloqueada no proxy
blindado (`404`), e o monitoramento continua lendo as métricas pela rede interna. O envio de
arquivos é recusado sem token (`403 XSRF`), e as rotas de login só redirecionam para `/`.

| Rota (Streamlit 1.66) | Sem autenticação devolve | Avaliação |
| --- | --- | --- |
| `/_stcore/health` | `ok` | Necessária ao health check |
| `/_stcore/host-config` | Origens permitidas do Streamlit Cloud | Sem dado do projeto |
| `/_stcore/metrics` | Sessões ativas, conexões e tamanho dos caches | **Protegida no proxy** (`404`). No Replit, sem proxy, o risco fica aceito: são números agregados, sem dado pessoal, e a opção que exporia dados por usuário está desligada |
| `/_stcore/upload_file/...` (PUT) | `403 XSRF token missing or invalid` | Protegida |
| `/auth/login`, `/oauth2callback` | `302` para `/` | Inertes: não há login configurado. Cada acesso gera "misconfigured origin" no log, o que deixa rastro de sondagem |
| `/media/...`, `/component/...` | `404` | Sem arquivos |

O proxy blindado (`nginx-blindado.conf`, aplicado por cima da Aula 11 com
`compose.blindagem.yml`) também acrescentou os cabeçalhos que faltavam no site publicado
(Aula 12):

- `X-Frame-Options` e `Content-Security-Policy: frame-ancestors 'self'`;
- `X-Content-Type-Options: nosniff`;
- `Referrer-Policy: no-referrer`;
- `Permissions-Policy`.

O app continuou funcionando normalmente atrás desse proxy.

## Fase 2: War Room

### Desafio 2.1: telemetria sob rajada de carga

O script do roteiro (`teste_carga_obs.py`) foi mantido e recebeu as rotas reais. A rota
`/rota-inexistente-404` do roteiro ficou na lista de propósito. Ela mostra que o Streamlit
responde `200` a qualquer caminho desconhecido, devolvendo a página inicial. O `404` real
vem de `/media/`, e erros `5xx` não apareceram em nenhuma rodada.

Fizemos dois ajustes ao roteiro:

1. **Rajada sustentada de 6.000 requisições.** As 200 requisições do roteiro terminaram em
   0,87 s, antes de qualquer leitura do `docker stats`. A rajada sustentada permitiu medir o
   consumo durante a carga.
2. **Sessões reais de navegador** (`sessoes_navegador.py`). Requisições HTTP simples não
   executam o código do app: no Streamlit, ele roda pelo WebSocket, quando a página abre.

![Rajada mista](captura-3-carga.png)

| Métrica | Repouso | Durante a rajada (200 / 6.000 req) | Sessões reais (8 simultâneas) | Diagnóstico |
| --- | --- | --- | --- | --- |
| CPU (%) | 0,46% | 118% (cerca de 1,2 núcleo) | Pico de 207% ao carregar o Recorte territorial | HTTP simples já ocupa mais de um núcleo. O app em si é que pede CPU. Num plano de 0,5 vCPU, este é o gargalo |
| RAM (usada / limite) | 56,6 MiB / 1,5 GiB | 59 a 65 MiB | 159 MiB (Início); 1,22 GiB (Recorte territorial) | A memória depende dos **dados** carregados, não do número de usuários: 8 sessões no Recorte territorial não somaram nada à primeira (cache compartilhado). Pico de 81% do limite (1,22 de 1,5 GiB) |
| NET I/O (backend) | 7,2 kB / 252 B | 3,9 MB / 23,8 MB | 6,1 MB / 79 MB acumulados | Saída dominada pela página inicial e pelo WebSocket |
| Latência média / p95 | n/a | 42,5 / 302 ms (200 req); 27,7 / 51,7 ms (6.000 req) | 1,1 a 1,5 s com 1 sessão; 4,5 a 5,1 s com 8 | O p95 alto da rodada curta é o aquecimento. Com 8 sessões simultâneas, a página passa da meta de 3 s (RNF02) |
| HTTP 2xx / 4xx / 5xx | n/a | 150 / 50 / 0 (200 req); 4.500 / 1.500 / 0 (6.000 req) | Todas desenharam a página | Nenhum erro de servidor. Os 4xx são o `/media/` inexistente, como planejado |

**Logs** (`evidencias/08-logs.txt`):

- **O Streamlit não registra requisições.** O log do app tem só a inicialização e os avisos
  `misconfigured origin for redirect_uri`, nos horários exatos das sondagens às rotas de
  login. Quem registra o tráfego é o **proxy**, com o log de acesso que criamos (código HTTP,
  tempo de resposta e tempo do backend).
- **Contagem total no log do proxy:** `200` × 6.638, `404` × 1.577, `101` (WebSocket) × 19,
  `302` × 4 e `403` × 2. O log de erro do proxy ficou vazio.
- **Nem todo 404 é ataque.** Além dos do teste, o próprio navegador do Streamlit gera 404 ao
  abrir uma subpágina (`/Recorte_territorial/_stcore/health`). Um alerta de taxa de 4xx
  precisa desconsiderá-los.

Pela regra R6, nada do que o usuário digita aparece nesses logs: o app não usa parâmetros
de URL, e as notas trafegam pelo WebSocket, que o log não registra.

### Desafio 2.2: engenharia do caos, "o Radar ENEM caiu!"

**Dinâmica.** No lugar do colega sabotador, o script `sabotar.sh` sorteou uma das três falhas
do roteiro (A: rede, B: pausa, C: memória) e a injetou sem mostrar qual. A escolha ficou
gravada num arquivo lacrado, aberto só depois da recuperação. O diagnóstico foi feito às
cegas, e cada passo, com hora, saída e código, ficou em `evidencias/09-incidente.txt`. Os
horários do diário são locais (UTC−3); os do Docker, em UTC.

![Incidente](captura-4-incidente.png)

| Hora | Fase | O que foi visto |
| --- | --- | --- |
| 19:55:11 | Antes | Health `200` |
| 19:55:13 | Sabotagem | Falha injetada, sem revelar qual |
| 19:55:16 | Detectar | Health **ainda `200`**; os três contêineres `Up`, backend `(healthy)` |
| 19:55:25 | Investigar | `docker inspect`: `running`, `OOM=false`, `Paused=false`, mas `Memory=209715200`, ou seja, **200 MiB**, quando o planejado era 1.536 MiB. Uso: 131,8 MiB / 200 MiB. Redes e logs normais |
| 19:55:41 | Investigar | Uso real reproduzido: um usuário abre o Recorte territorial. O título aparece em 1,6 s, e o processo morre em seguida |
| 19:55:51 | Investigar | `exited`, **`OOM=true`, `Exit=137`**. Health sem resposta em 10 s |
| 19:56:11 | Causa raiz e recuperação | Limite reduzido abaixo do pico de 1,22 GiB. Recuperado com `docker update --memory 1536m` e `docker start`, sem rebuild |
| 19:56:17 | Validar | Health `200` |
| 19:56:28 | Validar | A página que derrubou o serviço abriu em 1,5 s. Memória em 1,12 GiB de 1,5 GiB, `(healthy)` |
| 19:56:34 | Conferência | Arquivo lacrado: **`C`**, falha de memória. Diagnóstico correto |

**MTTR:** **61 s** da detecção ao health `200`, e 72 s até validar a página pesada. A
interrupção real para o usuário, do OOM ao health `200`, foi de 33 s.

**Lições do incidente.**

1. **O health check não pegou a falha.** Com o limite errado, o serviço seguiu `healthy` até
   o primeiro uso real. Foi o `docker inspect`, e não o health, que mostrou a causa. A Regra
   de Ouro do roteiro (inspecionar antes de reiniciar) foi decisiva: um `restart` às cegas
   teria mantido o limite de 200 MiB e a falha voltaria no próximo acesso.
2. **Um alerta de "RAM > 85%" também não teria avisado.** Antes da queda, o uso era de 66%
   do novo limite. O sinal útil é o **limite configurado diferente do planejado** e o
   **evento de OOM**. Os dois entram no alerta abaixo.
3. **Reproduzir o sintoma transformou a falha latente em queda.** No laboratório, isso
   confirmou o diagnóstico. Em produção, o certo seria corrigir o limite primeiro e
   confirmar depois.

**Alerta operacional (item 6)**, para incorporar ao `RUNBOOK.md` da Aula 7:

| Campo | Especificação (Radar ENEM) |
| --- | --- |
| Métrica monitorada | (1) Disponibilidade sintética: `GET /_stcore/health` pelo endereço público. (2) Eventos do contêiner do backend: `die` com código 137 ou `OOMKilled=true`. (3) Memória usada em relação ao limite, e o limite configurado (`HostConfig.Memory`) |
| Limiar, gatilho e janela | Alerta **crítico**: health diferente de `200` em 2 checagens seguidas a cada 30 s (1 min); ou qualquer evento OOM, na hora. Alerta de **aviso**: memória acima de 85% do limite por 5 min (o pico normal é de 75 a 81%); ou limite configurado diferente de 1.536 MiB, checado a cada deploy e a cada hora |
| Impacto esperado no usuário | A página fica em branco ou em "Connecting". Quem estava no meio de uma consulta perde a sessão e o resultado. Na falha de memória, o usuário vê o título e a página para, sem mensagem de erro |
| Ação de resposta imediata | Seguir o RUNBOOK sem reiniciar às cegas: (1) `docker ps -a`; (2) `docker inspect` com estado, `OOMKilled`, `ExitCode` e `HostConfig.Memory`; (3) `docker logs --tail 30` do app e o log de erro do proxy. Se for OOM, conferir o limite contra o planejado (1.536 MiB), restaurar com `docker update` e então `docker start`. Validar o health e abrir o Recorte territorial (página mais pesada). Registrar a causa e o MTTR. Se o limite estiver certo e o pico tiver passado de 85% por demanda real, abrir decisão de aumentar a instância (seção 2.3) |

O projeto já tem um monitor externo, o workflow `monitor-producao.yml`, que roda
`checar_saude.py` contra o link público a cada 3 horas (AV6). A janela de 1 minuto do alerta
crítico pede uma frequência maior: um serviço de checagem a cada 30 s ou 1 min, ou o
monitoramento do próprio Replit.

### Desafio 2.3: auditoria FinOps

**A estimativa do Incremento 1, revista com as medições.** A publicação atual é a Reserved VM
compartilhada do Replit, com 0,5 vCPU, 2 GB e cerca de US$ 15 por mês
(`docs/av6/nuvem.md`, preço do Replit consultado em 16/11/2026).

- **Memória: bem dimensionada, sem folga para cortar.** O pico medido foi de 1,22 GiB, 61% de
  2 GB, e não cresce com o número de usuários. No Replit, o monitoramento registrou 838 MiB de
  pico (41%). Uma máquina de 1 GB não serve: o incidente mostrou o OOM com um limite menor
  que o pico.
- **CPU: subdimensionada para acessos simultâneos.** Uma sessão do Recorte territorial chegou
  a 2 núcleos por instantes. Com 8 sessões simultâneas numa máquina de 8 threads, a página
  levou de 4,5 a 5,1 s, acima da meta de 3 s. Num plano de 0,5 vCPU, o efeito seria maior.
  Para o uso acadêmico (poucas dezenas de visitas), o plano atual atende. Para um lançamento
  público com picos, o próximo passo seria a VM dedicada (1 vCPU, 4 GB, cerca de US$ 35 por
  mês), decidida com medição no próprio Replit.
- **A VPC do Incremento 4 (Aula 11) está superdimensionada em custo fixo para este tráfego.**
  Só o NAT Gateway e o balanceador custam o triplo da VM atual antes de qualquer acesso.

| Serviço / recurso | Camada | Tier / config. | Custo/mês (estimado) | Risco de ociosidade | Medida de contenção |
| --- | --- | --- | --- | --- | --- |
| Replit Reserved VM (atual) | Aplicação | Compartilhada, 0,5 vCPU, 2 GB, sempre ligada | US$ 15 | Ligada 24/7 com acesso esporádico. Depois da banca, cobra sem uso | Teto mensal de US$ 20 com alertas de consumo em 70% (US$ 14) e 90%. Decisão registrada (DL) de desligar ou mudar para Autoscale logo após a entrega de 11/12 |
| Agente de IA e créditos do Replit (atual) | Ferramenta | Sob demanda | Variável | Consumo invisível de créditos fora da VM | Prompt fechado da equipe (DL-08); conferir os créditos antes e depois de cada uso |
| NAT Gateway (proposta da Aula 11) | Rede | 1 gateway | Cerca de US$ 33 fixos + US$ 0,045/GB | Cobra por hora mesmo sem tráfego, e os microdados do INEP têm vários GB por edição | Endpoint de gateway do S3 (sem cobrança por GB). Pipeline só em janelas agendadas, com o NAT criado e removido por automação, ou uma instância NAT pequena |
| Application Load Balancer (proposta) | Entrada | 1 balanceador | Cerca de US$ 16 fixos + uso | Custo fixo alto para poucas visitas | Só ao sair do Replit. Até lá, o proxy do Replit cumpre o papel |
| Instâncias do app (proposta) | Aplicação | 2 × 2 GiB (cerca de US$ 12 cada) | Cerca de US$ 24 | A segunda instância fica ociosa na maior parte do tempo | Começar com 1 instância e escalar por CPU, pois a memória não cresce com usuários |
| PostgreSQL gerenciado e snapshots (proposta) | Dados | Menor classe, 20 GB | Cerca de US$ 14 | O app não usa banco hoje. Snapshots manuais esquecidos continuam cobrando | Não criar até haver necessidade (seção 8 da Aula 11). Retenção automática de 7 dias. Revisão mensal de snapshots e volumes órfãos |
| Logs e métricas | Observabilidade | Retenção padrão do provedor | Menos de US$ 1 | Retenção infinita por padrão. Os logs de acesso guardam o IP dos visitantes (LGPD) | Retenção de 30 dias, sem guardar o que o usuário digita (R6) |

Os valores dos recursos propostos são referências de preço sob demanda da AWS na região
us-east-1. A região São Paulo custa mais. Antes de qualquer decisão, é preciso conferir na
calculadora do provedor.

**Gatilho de alerta de orçamento.** Teto mensal de US$ 20 para a publicação, com alerta em
**70% (US$ 14)**, ação em 90% e revisão semanal do painel de Billing até a entrega. Numa
conta AWS, o equivalente é um AWS Budget com o mesmo teto, alerta de 70% sobre o gasto real e
de 100% sobre a previsão do mês.

## Contribuição individual

O roteiro pede ao menos um commit de cada integrante no repositório (por exemplo, o
`.env.example`, o script de carga ou a documentação). A metodologia adotada pela equipe
**não exige commit individual de cada integrante em cada entrega**. Ela exige que **toda
mudança passe pela revisão dos demais membros no Pull Request** que reúne os commits. Essa
regra vem de dois documentos do projeto:

- **Plano de Trabalho (AV1), seção "Metodologia de desenvolvimento e governança":** "Toda
  integração relevante ocorrerá por Pull Request revisado por pelo menos um integrante
  diferente do autor". A Definition of Done do mesmo plano inclui a "revisão por outro
  integrante".
- **Decisão do PO na DL-10 (24/11/2026), item 1** (`docs/decisoes/README.md`): o PO executa
  o pente fino e "os outros dois integrantes revisam os PRs. A rastreabilidade continua no
  GitHub: cada mudança entra por PR, com revisão e CI".

Por isso, a rastreabilidade individual desta entrega fica no Pull Request:

- quem é o autor dos commits;
- quais integrantes revisaram, com os pedidos de ajuste e a aprovação registrados no GitHub;
- o CI verde antes do merge.

A Tabela de Contribuição Individual do PDF final usa esses registros: autoria, revisão e
merge de cada PR. A autoria individual por commit continua valendo onde o Plano a prevê: nos
módulos autorais da AV4, cada um em branch própria com os commits do respectivo autor.

**Divergência de calendário entre as disciplinas.** As exigências desta disciplina de
Computação em Nuvem chegaram **depois** da entrega da plataforma finalizada na disciplina de
Projeto Aplicado. Entre elas estão o commit individual de cada integrante, o `.env.example`,
o script de carga e os ajustes no `docker-compose.yml`. As datas estão no próprio
repositório:

- a plataforma foi publicada em 19/11/2026 (tag `v1.0-beta`);
- a versão final da AV6 foi fechada em 24/11/2026 (tag `v1.0`; o último registro de publicação no repositório é o do PR #38 (24/11/2026, 10:59), anterior à tag);
- este roteiro foi executado em 29/11/2026, com entrega em 11/12/2026.

Quando o roteiro chegou, o trabalho já estava desenvolvido e integrado pelas regras do
Plano de Trabalho, com Pull Request revisado. Criar commits depois disso só para cumprir o
novo critério produziria uma rastreabilidade artificial, que não corresponde ao modo como o
produto foi feito.

A situação reflete um **problema de padronização das entregas entre os docentes das
diferentes disciplinas que compartilham o mesmo projeto**. Não é o primeiro caso: a DL-07
(08/11/2026) registra que a disciplina de Engenharia de Dados fixou o relatório final para
19/11/2026, e não para a data do AVA (24/11/2026), o que obrigou a equipe a refazer o
cronograma e cortar um módulo. Para os próximos projetos integradores, a sugestão é combinar
entre os docentes, no início do semestre, um conjunto comum de critérios e datas: forma de
rastrear a contribuição individual, artefatos obrigatórios e prazos.

A **proteção da branch `main`** proposta no Desafio 1.3 (PR obrigatório, 1 aprovação e CI)
transforma essa regra combinada em regra imposta pelo GitHub.

### Tabela de contribuição por commit

| Aula | Commits | Autor | Revisão |
| --- | --- | --- | --- |
| 3 | `d6010cf` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 4 | `f115529` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 5 | `a0e90a9`, `7b48daf` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 7 | `542f6f2`, `8ea20c4` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 8 | `96aa167` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 9 | `5e2355b` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 11 | `da9a244` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 12 | `40293b3` | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |
| 13 | commits desta aula no mesmo PR | Vinicius_joacir | PR que substitui o #41 (aprovação pendente) |

O PR #41 recebeu de `kiraabin` um pedido de alterações em 29/11/2026.

Os artefatos desta aula, que vão no PR, são:

- `.env.example` e `.gitleaksignore` na raiz;
- nesta pasta, o gancho `pre-commit`, os scripts, o `nginx-blindado.conf` e este relatório.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `fase1.sh` | Desafios 1.1 a 1.3: gitleaks, barreira e prova de fogo, variáveis, portas, camadas e rotas |
| `pre-commit` | Gancho de pre-commit com gitleaks (instalar em `.git/hooks/`) |
| `../../.gitleaksignore`, `../../.env.example` | Falso positivo justificado; nomes das variáveis de ambiente |
| `nginx-blindado.conf`, `compose.blindagem.yml` | Proxy da Aula 11 com métricas bloqueadas, cabeçalhos de segurança e log com tempos |
| `teste_carga_obs.py`, `sessoes_navegador.py`, `fase2_carga.sh` | Desafio 2.1 |
| `sabotar.sh`, `registrar.sh` | Desafio 2.2: falha sorteada às cegas e diário do plantão |
| `evidencias/01` a `09` | Saídas completas. A `06` é a varredura desta própria entrega antes do commit |
| `captura-*.png` | Capturas de terminal geradas das evidências |
