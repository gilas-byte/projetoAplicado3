# RUNBOOK: Radar ENEM em produção (Replit)

> **Serviço encerrado em 14/12/2026** (DL-13): a publicação no Replit foi parada no
> encerramento acadêmico do projeto, e o monitor externo ficou só com disparo manual. Este
> runbook fica como registro da operação e como guia para uma eventual reativação
> (seções 4 e 10). Encerramento em [`docs/encerramento.md`](docs/encerramento.md).

Procedimentos de operação da publicação oficial do Radar ENEM. Atende aos itens 16
(runbook) e 17 (backup e recuperação) do Checklist Unificado de Computação em Nuvem
(issue #43, tarefa D).

- **Link público:** <https://radarenem-projetoaplicado3-kirasapiens.replit.app>
- **Responsável pela publicação:** Samuel Silva de Rezende (PO), dono da conta do Replit.
- **Fontes deste documento:** [`docs/deploy/replit.md`](docs/deploy/replit.md) (passo a passo
  e medições), [`docs/av6/nuvem.md`](docs/av6/nuvem.md) (modelo de serviço, custo e operação),
  [`docs/releases/README.md`](docs/releases/README.md) (versões) e as Aulas 7, 8 e 13 de
  Computação em Nuvem.

O runbook da Aula 7 ([`Computação-em-Nuvem/aula07-producao/RUNBOOK.md`](Computação-em-Nuvem/aula07-producao/RUNBOOK.md))
cobre o **contêiner de laboratório** (Docker). Este cobre o **serviço em produção**. O que
foi laboratório ou proposta (Docker, PostgreSQL, proxy Nginx, VPC) não está implantado.

## 1. Serviço

O Radar ENEM é um app Streamlit sem estado. A pessoa digita as notas e o app as compara com
distribuições agregadas do ENEM de 2019 a 2022. Não há login, banco de dados, fila nem API
separada, e nada do que o usuário digita é gravado (`docs/privacidade.md`, R6).

| Componente | Como está implantado |
| --- | --- |
| Hospedagem | Replit, PaaS em nuvem pública, **Reserved VM compartilhada** (0,5 vCPU, 2 GB, sempre ligada), região South America |
| Entrada pública | Proxy do Replit com TLS no domínio `*.replit.app` (HTTPS 443 e WebSocket seguro) |
| Aplicação | Um processo `streamlit run app/app.py` na porta interna 8501 |
| Dados | Cinco artefatos Parquet agregados em `data/analytics/` do **projeto privado** do Replit, lidos em memória. Fora do Git (R1) |
| Código | Repositório GitHub `gilas-byte/projetoAplicado3`, `main` protegida (PR com aprovação e CI) |
| Monitor externo | Workflow `.github/workflows/monitor-producao.yml` no GitHub Actions, a cada 3 h |

Justificativa do provedor e do modelo de serviço (PaaS x IaaS x serverless; Reserved VM x
Autoscale): `docs/av6/nuvem.md`, seção 1, e DL-06 e DL-08 em `docs/decisoes/README.md`.

## 2. Pré-requisitos

- Acesso de dono ou colaborador ao projeto **privado** do Replit (conta do PO, plano Core,
  cujos créditos pagam a publicação).
- Os cinco artefatos da camada ANALYTICS, gerados pelo pipeline. Eles nunca vão para o Git,
  para imagens, capturas ou evidências (R1 e R3):

  | Arquivo | Página que usa |
  | --- | --- |
  | `dist_notas.parquet` | Início (histograma) |
  | `dist_exata.parquet` | Início (percentil exato) |
  | `dist_equidade.parquet` | Equidade socioeconômica |
  | `dist_territorial.parquet` | Recorte territorial |
  | `dist_capital.parquet` | Capital escolar familiar |

- Hashes de referência em [`docs/deploy/artefatos.sha256`](docs/deploy/artefatos.sha256).
- Para os comandos de checagem fora do Replit: Python 3.12 e um clone do repositório.

## 3. Variáveis de ambiente

O app **não usa senha, token, chave de API nem banco**. Nenhuma variável é obrigatória: sem
elas, o app lê os caminhos padrão em `data/analytics/`. Os nomes, sem valores, estão em
[`.env.example`](.env.example); o `.env` está no `.gitignore`.

| Variável | Para que serve | Em produção |
| --- | --- | --- |
| `RADAR_DIST_NOTAS`, `RADAR_DIST_EXATA`, `RADAR_DIST_TERRITORIAL`, `RADAR_DIST_EQUIDADE`, `RADAR_DIST_CAPITAL` | Caminho de cada artefato | Não definidas (caminhos padrão) |
| `RADAR_ANALYTICS` | Pasta lida por `scripts/auditar_artefatos.py` | Não definida |
| `RADAR_VERSAO` | Versão no rodapé (build da imagem Docker) | Não definida; o rodapé mostra o commit e a data dos dados pelo manifesto da auditoria |
| `STREAMLIT_BROWSER_SERVER_ADDRESS` | Evita a consulta a um serviço externo para descobrir o IP | Não definida |

A configuração do Streamlit está em [`.streamlit/config.toml`](.streamlit/config.toml):
sem estatísticas de uso (`gatherUsageStats = false`), erros só com o tipo
(`showErrorDetails = "type"`), XSRF e CORS explícitos e servidor de estáticos restrito a
`app/static/`.

## 4. Inicialização

A plataforma lê o [`.replit`](.replit):

| Etapa | Comando |
| --- | --- |
| Build da publicação | `pip install -r requirements.txt` |
| Execução da publicação | `streamlit run app/app.py --server.address 0.0.0.0 --server.port 8501 --server.headless true --server.fileWatcherType none` |
| Botão *Run* do editor (teste antes de publicar) | o mesmo, com `pip install -q` antes e sem `--server.fileWatcherType none` |

Depois de cada publicação ou reinício, **aqueça o app**: abra uma vez as quatro páginas. A
primeira abertura do Recorte territorial carrega 2,2 milhões de linhas; na medição de
29/11/2026 pelo link público, levou 18 s (`docs/deploy/medicoes/producao-antes-2026-11-29.json`).

Exceção: quando a publicação for medida com `scripts/medir_producao.py`, não aquecer antes
da medição. A linha de base de 29/11 foi tirada com o cache frio, e a comparação só vale
nas mesmas condições.

## 5. Portas e fluxos

| Origem | Destino | Porta | Situação |
| --- | --- | --- | --- |
| Navegador | Proxy do Replit | **443** (HTTPS e WSS) | Única porta pública |
| Navegador | Proxy do Replit | 80 (HTTP) | Responde **301** para o HTTPS (conferido em 30/11/2026) |
| Proxy do Replit | Streamlit na VM | 8501 interna (`localPort = 8501`, `externalPort = 80` no `.replit`) | Não exposta diretamente |
| Streamlit | `data/analytics/*.parquet` | Leitura local | Sem rede |
| App | Terceiros | Nenhuma | Fontes em `app/static/`, sem telemetria |

Não há banco, cache nem SSH expostos: esses serviços não existem na produção. Tabela
completa em `docs/av6/nuvem.md`, seção 4.

## 6. Health check

```bash
curl -sS https://radarenem-projetoaplicado3-kirasapiens.replit.app/_stcore/health   # esperado: ok (HTTP 200)
```

Checagem completa, de fora do Replit (saúde, página inicial e privacidade):

```bash
python scripts/checar_saude.py https://radarenem-projetoaplicado3-kirasapiens.replit.app --vezes 20
```

| Código de saída | Significado | Ação |
| --- | --- | --- |
| 0 | Saúde e página responderam; nenhum artefato servido | Nenhuma |
| 1 | Saúde ou página falharam, ou alguma sondagem de privacidade ficou inconclusiva (sem resposta, 5xx, 429, 408...) | Seção 9 |
| 2 | Algum artefato Parquet pôde ser baixado pelo link | **Incidente de privacidade**, seção 9 |

**Limite:** `/_stcore/health` só confirma que o servidor responde. Ele continua `ok` mesmo
sem os artefatos; nesse caso, as páginas mostram "Artefato do módulo ausente". Depois de
publicar, abra as quatro páginas. Consulta de controle: página Início, Matemática, edição
2022, nota 650 → **acima de 81,4%** dos participantes.

## 7. Logs e métricas

| O quê | Onde |
| --- | --- |
| Logs da aplicação e da publicação (build, início, erros) | Ferramenta **Publicação** do projeto no Replit, aba **Registros** |
| CPU, memória, requisições, status HTTP e latência | Ferramenta **Monitoramento**: blocos *Integridade do projeto*, *Desempenho* (requisições, status HTTP em 24 h, durações) e *Recursos* (CPU e memória, de 1 hora a 1 semana) |
| Consumo e custo | Configurações da conta → **Uso** (por recurso e por projeto) e **Faturamento** |
| Disponibilidade e privacidade vistas de fora | Aba **Actions** do GitHub, workflow "Monitor da publicação", com o resumo JSON de cada execução |
| Medições pelo navegador | `scripts/medir_producao.py` → `docs/deploy/medicoes/producao-*.json` |

O Streamlit **não registra requisições** (achado da Aula 13): o log tem só a inicialização,
avisos e erros. Nada do que o usuário digita aparece em log (R6): as notas trafegam pelo
WebSocket e o código não as escreve.

Referência de uso normal:

| Data | Versão | Memória | CPU |
| --- | --- | --- | --- |
| 19/11/2026 (beta) | `st.cache_data` | pico de 838 MiB (41% dos 2 GiB), média de 782 MiB | média de 16%, pico de 50% |
| 30/11/2026 (v1.0.1) | `st.cache_resource` | **cerca de 1.890 MiB (cerca de 92%)**, estável desde as 10:15, sem crescimento | cerca de 8%, picos de 110% e 55% na partida a frio |

A v1.0.1 guarda os artefatos uma vez para todas as sessões, em vez de copiá-los a cada
clique: gasta menos CPU por consulta e mais memória fixa. A margem que sobra é pequena; a
decisão e o gatilho de ação estão na DL-12 (`docs/decisoes/README.md`).

Na partida, o log mostra uma sequência de `healthcheck failed ... returned status 500`
(42 vezes em 30/11) até o servidor subir (`Uvicorn server started`). É o tempo de carga,
não um erro, e não aparece depois que o app fica no ar.

## 8. Alerta operacional

| Campo | Ativo hoje | Proposta (Aula 13) |
| --- | --- | --- |
| Métrica | `GET /_stcore/health`, página inicial e sondagem dos artefatos pelo link público (`checar_saude.py`) | Health sintético a cada 30 s; evento de falta de memória (OOM) e reinício do processo; memória em relação aos 2 GiB |
| Limiar e janela | Qualquer falha numa execução a cada 3 h (5 requisições por endpoint, 10 s de limite cada) | **Crítico:** health diferente de 200 em 2 checagens seguidas (1 min) ou qualquer OOM. **Aviso:** memória acima de 1.950 MiB (cerca de 95% dos 2 GiB) por 5 min, ou qualquer reinício por falta de memória (o uso normal da v1.0.1 é de cerca de 92%, DL-12) |
| Notificação | E-mail do GitHub a quem acompanha o repositório quando o workflow falha. **No Replit (ligados e conferidos em 30/11/2026):** e-mail de tempo de atividade ("Ativar notificações por e-mail sobre o tempo de atividade do aplicativo") e "Alertas de monitoramento", com a aba *Alertas* do Monitoramento (0 ativos em 30/11) | Checagem de 30 s e alerta de memória acima de 1.950 MiB (cerca de 95%) |
| Impacto no usuário | Página em branco ou em "Connecting"; quem estava no meio de uma consulta perde o resultado | Igual |
| Ação | Seção 9 | Seção 9 |

**Limitação conhecida:** o GitHub pode atrasar ou pular execuções agendadas. Nenhuma execução
rodou entre 23:45 de 29/11 e a manhã de 30/11/2026. Depois de cada publicação, dispare o
monitor à mão (Actions → "Monitor da publicação" → *Run workflow*). O GitHub também desativa
workflows agendados depois de 60 dias sem atividade no repositório.

## 9. O que fazer quando cair

Regra da Aula 13: **investigar antes de reiniciar.** Um reinício às cegas pode esconder a
causa e a falha volta no próximo acesso.

| Sintoma | Diagnóstico | Ação |
| --- | --- | --- |
| Monitor falhou ou link fora do ar | Painel da publicação: estado e logs das últimas execuções; `curl` no health | Se o log mostrar erro do app depois de uma publicação nova: **rollback** (seção 10). Se não houver causa no código: reiniciar a publicação pelo painel e validar (seção 6) |
| Processo encerrado sem erro no log, memória no teto | Painel de Monitoramento: memória perto de 2 GiB antes da queda | Reiniciar e aquecer. Se repetir, aplicar a DL-12: antecipar a v1.1 (artefatos compactos em memória). A VM dedicada (1 vCPU, 4 GB, cerca de US$ 35/mês; `docs/av6/nuvem.md`, seção 6) só entra, com DL nova, se a compactação não resolver |
| Página com "Artefato do módulo ausente" | No Shell: `ls data/analytics` e `python scripts/auditar_artefatos.py` | Restaurar os artefatos (seção 11) e **republicar**: a publicação é uma cópia congelada do projeto |
| Lentidão acima de 3 s (RNF02) | `python scripts/medir_producao.py` de fora do Replit; painel de CPU | Comparar com a linha de base de 29/11; se persistir, decisão sobre a VM dedicada |
| `checar_saude.py` com saída 1 só por sondagem inconclusiva | O JSON lista os caminhos em `sondagens_inconclusivas` | Rodar de novo em alguns minutos. Se continuar, tratar como possível falha do app (primeira linha) |
| `checar_saude.py` com saída 2 (artefato exposto) | O JSON lista os caminhos em `artefatos_expostos` | **Tirar a publicação do ar imediatamente** pelo painel, avisar a equipe, corrigir por PR e só então republicar |

Registrar cada incidente (hora da detecção, causa, ação e hora da volta) num comentário da
issue de acompanhamento. Referência de tempo de recuperação: no laboratório da Aula 13, o
incidente de falta de memória teve MTTR de 61 s.

## 10. Atualização e rollback

As versões são marcadas por tag (`v1.0-beta`, `v1.0`, `v1.0.1`) e descritas em
[`docs/releases/README.md`](docs/releases/README.md). O código só muda pelo GitHub, por PR
com revisão e CI.

**Atualizar** (procedimento completo e prompt do agente em
[`docs/deploy/prompt-agente-republicar.md`](docs/deploy/prompt-agente-republicar.md)):

1. No Shell do Replit, guardar o estado atual numa branch de backup, `git fetch origin` e
   `git reset --hard origin/main` (o Replit exige `DANGEROUSLY_ALLOW_GIT=1` nesses comandos).
2. `pip install -r requirements.txt`, `python scripts/auditar_artefatos.py` (OK) e
   `python -m unittest discover -s tests`.
3. Parar e iniciar de novo o *Run* e conferir a mudança no editor.
4. *Republish* com a mesma configuração (Reserved VM compartilhada, monitoramento ligado,
   análises de visitantes e widget de feedback desligados).
5. Validar: seção 6, aquecimento das quatro páginas (salvo a exceção da seção 4) e execução
   manual do monitor. Conferir também `git log -3` no Replit: a publicação cria sozinha um
   commit "Published your App" e pode acrescentar pacotes Nix ao `.replit` (aconteceu em
   29/11/2026, commit `71751ae`). Não reverter no Replit; se o `.replit` mudou, sincronizar
   por PR.
6. Registrar a republicação em `docs/deploy/replit.md`: data, ID do build, commit publicado,
   commit automático do Replit (e se ele mudou algum arquivo) e resultado da checagem.

**Nunca** fazer push nem "Sincronizar alterações" a partir do Replit.

**Rollback:** no Shell, `git checkout <tag anterior>` (por exemplo, `v1.0`; com
`DANGEROUSLY_ALLOW_GIT=1` e a branch de backup do passo 1), auditoria e *Republish*. A
auditoria é obrigatória: o rodapé mostra o commit gravado no manifesto
(`versao_codigo_git`) por `auditar_artefatos.py`, e sem ela continuaria mostrando o commit
anterior ao rollback. Os artefatos não mudam entre
`v1.0` e `v1.0.1`, então o rollback de código não exige trocar dados.

Tempo medido de republicação: cerca de 3 min do clique ao app no ar (24/11/2026).

## 11. Backup e recuperação

| O que | Cópia | Como restaurar |
| --- | --- | --- |
| Código e configuração | Histórico completo no GitHub, versões por tag | Importar o repositório no Replit (`docs/deploy/replit.md`, passo 1) ou `git checkout <tag>` |
| Artefatos da ANALYTICS (5 arquivos, cerca de 13 MB) | Cópia de referência no computador do PO; identidade por SHA-256 em `docs/deploy/artefatos.sha256` | Reenviar os arquivos para `data/analytics/` do projeto, rodar `python scripts/auditar_artefatos.py --estrito` (confere o hash de cada um) e republicar |
| Microdados (RAW, 7,5 GB) e TRUSTED | Computador da equipe; hash dos zips em `data/raw/hashes.sha256` | Rodar o pipeline de novo (`scripts/etl.py` e os scripts dos módulos), que reproduz os artefatos |
| Dados do usuário | Não existem (R6) | Não se aplica |

**Restauração testada.** Na Aula 8 (29/11/2026), o artefato territorial foi apagado, o app
passou a mostrar "Artefato do módulo ausente", o arquivo foi restaurado do backup e os
hashes conferiram com `docs/deploy/artefatos.sha256`; a página voltou sem alertas
(`Computação-em-Nuvem/aula08-armazenamento/aula08.md`, desafio 2). O teste foi feito no
laboratório, com os mesmos arquivos publicados.

**Metas de recuperação.**

- **RPO:** zero. Código no GitHub, artefatos com cópia e reproduzíveis, nenhum dado de usuário.
- **RTO:** estimado em 30 a 60 minutos para recriar a publicação do zero (importar o
  repositório, enviar os artefatos, auditar e publicar), dominado por passos manuais.
  Não medido, por decisão do PO (DL-10): medir exigiria apagar o projeto às vésperas da
  entrega. O tempo medido é o da republicação, cerca de 3 min.

## 12. Custos e encerramento

**Custo real (painel de Uso, 30/11/2026, ciclo de 06/11 a 05/12/2026):**

| Recurso (Radar ENEM) | Quantidade | Preço | Custo |
| --- | --- | --- | --- |
| VM sempre ativa (Reserved VM, 0,5 vCPU, 2 GiB) | 267,88 h | US$ 0,0208 por hora | US$ 5,57 |
| Agent do Replit (configuração da publicação) | — | variável | US$ 1,53 |
| Dados enviados aos visitantes | 3,36 GiB | US$ 0,05 por GiB | US$ 0,17 |
| Armazenamento | — | — | US$ 0,00 |
| **Total do projeto no ciclo** | | | **US$ 7,27** |

Desde 19/11, cerca de US$ 0,52 por dia, ou cerca de US$ 15,6 por mês, como a estimativa
(`docs/av6/nuvem.md`, seção 6). O plano Core do PO custa US$ 10 por mês e inclui US$ 20 de
créditos; no ciclo, a conta gastou US$ 8,79 e restam US$ 11,21. A **recarga automática
está desativada**: o gasto não passa dos créditos sem uma ação do PO. A conta tem também
uma publicação Autoscale de outro projeto do PO (US$ 1,52 no ciclo), fora do escopo do
Radar ENEM.

O consumo é conferido uma vez por semana em **Uso**. O teto de US$ 20 com alerta em 70% é o
gatilho proposto na Aula 13: nas telas de Uso e Faturamento da conta (conferidas em
30/11/2026) não há alerta de gasto configurado; a contenção ativa é a recarga automática
desligada. Riscos de cobrança: troca para
Autoscale sem revisão, uso do Agent do Replit, ligar a recarga automática e a VM ligada sem
uso depois da avaliação.

A publicação fica no ar **pelo menos até a avaliação de Computação em Nuvem** (entrega em
11/12/2026 e validação docente depois). Desligar antes faria perder a evidência de URL
pública funcionando. Para encerrar depois: parar a publicação no painel do Replit, desativar
o workflow "Monitor da publicação" na aba Actions e registrar a decisão numa DL.

**Encerramento executado em 14/12/2026 (DL-13),** depois da nota de Computação em Nuvem:
publicação cancelada pelo PO no painel do Replit ("Cancelar publicação", que encerra a
cobrança da VM; "Pausar" tiraria o app do ar, mas manteria o faturamento); agendamento do monitor removido de
`.github/workflows/monitor-producao.yml` (fica só o disparo manual); projeto privado do
Replit guardado, sem publicação e, portanto, sem custo de VM. Para reativar: seção 4
(inicialização), seção 10 (publicação) e o bloco `schedule` do monitor.
