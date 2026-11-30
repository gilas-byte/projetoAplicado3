# Aula 7: Do protótipo à produção (Radar ENEM)

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo).

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

Aplicação: o Radar ENEM do Projeto Aplicado (Streamlit), com o `Dockerfile` da raiz do
repositório. Laboratório local com Docker 29.1.3, em 29/11/2026. As saídas completas dos
comandos estão em `evidencias/`, e a operação está descrita no `RUNBOOK.md`.

## Etapa 1: Preparação e inspeção

| Item | Situação |
| --- | --- |
| Aplicação no repositório | `app/` e `scripts/`, branch `atividades-computacao-em-nuvem` |
| Imagem ou Dockerfile | `Dockerfile` e `.dockerignore` da raiz; imagem `radar-enem-app` |
| Porta | 8501 no contêiner, 5000 no hospedeiro |
| Endpoint de validação | `/_stcore/health` |
| Versões identificáveis | Tags `radar-enem-app:v2` (Aula 5) e `radar-enem-app:v3` (esta aula) |

A tag `radar-enem:v2` do roteiro já era a mini API da Aula 3. Por isso o app real usa o
nome `radar-enem-app`.

## Etapa 2: Configuração para produção

A configuração está no arquivo `radar.env`, passado com `--env-file`: os caminhos dos
cinco artefatos agregados (`RADAR_DIST_*`), que o código já lia de variáveis de ambiente.
Os dados entram por volume somente leitura em `/dados`, fora da imagem e do Git.

- Configuração externa: sim (`radar.env`).
- Credenciais no código: nenhuma. O app não usa senha, token nem banco.
- Portas e variáveis documentadas: sim (`RUNBOOK.md`).

## Etapa 3: Health check e observabilidade

| Item | Registro |
| --- | --- |
| Endpoint de saúde | `http://localhost:5000/_stcore/health`, também usado pelo `HEALTHCHECK` da imagem a cada 30 s |
| Resposta esperada | `ok`, HTTP 200; `docker ps` mostra `(healthy)` |
| Porta exposta | `127.0.0.1:5000 -> 8501/tcp` |
| CPU observada | 0,3% em repouso, depois de abrir as páginas |
| Memória observada | 154 MiB com a página Início; 1,14 GiB com o Recorte territorial |
| Informação relevante nos logs | `Uvicorn server started on 0.0.0.0:8501`. O log de início também trazia o IP público do computador, obtido de um serviço externo (etapa 4) |

O health check só confirma que o servidor responde. Na Aula 5, o contêiner ficou
`healthy` enquanto a página Equidade mostrava "Artefato do módulo ausente".

## Etapa 4: Segurança e exposição

| Verificação | Resultado |
| --- | --- |
| Portas | Uma só: 8501 no contêiner, publicada apenas em `127.0.0.1:5000` |
| Serviços internos | Nenhum além do app; os dados são arquivos lidos do volume |
| Credenciais no repositório | Nenhuma encontrada por `git grep`; nenhum `.parquet`, `.csv`, `.zip`, `.env` ou `secrets.toml` versionado |
| Arquivos na imagem | Só `app/`, `scripts/`, `.streamlit/config.toml` e `requirements.txt` (`.dockerignore` em lista de permissão). Há 35 arquivos de teste das bibliotecas numpy e pyarrow e metadados do altair, desnecessários mas sem dados do projeto |
| Usuário do processo | `radar`, sem privilégio de root |
| Chamada externa | No início, o Streamlit consultava `checkip.amazonaws.com` e gravava o IP público no log. Corrigido com `STREAMLIT_BROWSER_SERVER_ADDRESS=localhost`; o log passou a mostrar só `URL: http://localhost:8501` |

**1. Qual porta precisa ser exposta ao usuário?** Só a da aplicação. No laboratório é a
5000 do hospedeiro, ligada à 8501 do contêiner. Em produção seria a 443 (HTTPS), por um
proxy reverso.

**2. Existe serviço que deveria ficar apenas na rede interna? Por quê?** Hoje não há
outro serviço. Os dados agregados ficam fora do alcance do usuário: o arquivo com a
distribuição exata guarda frequências que não podem ser publicadas (`docs/privacidade.md`,
R3). Se o projeto ganhasse um banco ou uma API de dados, eles ficariam só na rede interna,
acessíveis pelo app e não pela internet.

**3. O que aconteceria se uma credencial fosse colocada no código?** O repositório é
público: qualquer pessoa poderia lê-la e usá-la. Ela também ficaria no histórico do Git
mesmo depois de apagada do arquivo, então seria preciso revogá-la e gerar outra. Por isso
a configuração vai em variável de ambiente ou em um gerenciador de segredos.

**Responsabilidades em IaaS.** O provedor cuida do hardware, da rede física e da
virtualização. A equipe cuida do sistema operacional e de suas atualizações, do Docker,
do firewall, do HTTPS, da imagem e de suas dependências, dos dados, dos logs, do
monitoramento, do backup e da recuperação.

## Etapa 5: Incidente "o Radar ENEM caiu"

Falha simulada: o serviço subiu com limite de 512 MB de memória, e um usuário simulado
abriu a página Recorte territorial.

| Passo | O que foi feito e observado |
| --- | --- |
| Detectar | `docker ps` sem o contêiner; `curl` no health check: "Couldn't connect to server" |
| Investigar | `docker ps -a`: `Exited (137)`. `docker logs`: nenhuma mensagem de erro. `docker inspect`: `OOMKilled: true`, limite de 536870912 bytes |
| Causa | Memória insuficiente: o Recorte territorial leva o processo a mais de 1 GiB, e o limite era 512 MB |
| Recuperar | Contêiner recriado com `--memory 1536m`. Também entrou `--restart unless-stopped`, para o serviço voltar sozinho em quedas futuras; essa segunda mudança não corrige a causa |
| Validar | Health check `ok`, `docker ps` com `healthy`, Recorte territorial aberto com 1,14 GiB de 1,5 GiB (76%) |

**Registro do incidente.** Detecção: health check sem resposta. Causa: falta de memória
(OOM). Ação: recriar com limite de 1,5 GiB. Resultado: serviço de volta, com folga de
24% no pico.

O log da aplicação não registrou a queda; a causa só apareceu no `docker inspect`. O
script que simulava o usuário também não percebeu a queda, porque a página estática
carregou antes de a conexão cair.

## Etapa 6: Atualização para uma nova versão

**O que mudou entre v2 e v3?** O rodapé passou a mostrar "Versão do app: v3". A versão é
definida no build (`--build-arg RADAR_VERSAO=v3`) e também fica no rótulo
`org.opencontainers.image.version` da imagem. Sem a variável, como no Replit, o rodapé
continua igual.

**Como vocês validaram a nova versão?** Antes do build: 284 testes passaram dentro da
imagem, 2 deles novos para o rodapé, e o linter do CI (ruff 0.16.9) não apontou nada.
Depois da troca: health check `ok`, contêiner `healthy`, rótulo `v3` no `docker inspect` e
o texto "Versão do app: v3." lido no rodapé por um navegador automatizado
(`evidencias/v3-rodape.png`).

**Como voltar para a versão anterior se houver problema?** Recriar o contêiner com a tag
`radar-enem-app:v2`, que continua no Docker, sem rebuild. O rollback foi ensaiado: o
rodapé voltou ao texto antigo, e depois a v3 foi reimplantada.

**Quais evidências deveriam ser registradas em ambiente real?** Commit e tag da imagem
implantada, resultado dos testes e do CI, horário da troca e quem a fez, health check
antes e depois, CPU e memória nas horas seguintes, taxa de erros nos logs e o
procedimento de rollback.

## Etapa 7: Documentação operacional

`RUNBOOK.md`, com descrição, pré-requisitos, configuração, inicialização, health check,
logs, monitoramento, recuperação, atualização e portas.

## Diagrama da arquitetura atual

```
Usuário (navegador)
   |
   v
[ Porta exposta: 127.0.0.1:5000 no hospedeiro ]
   |
   v
[ radar-enem (radar-enem-app:v3): Streamlit na 8501, usuário radar,
  limite de 1,5 GiB, restart unless-stopped ]
   |
   +----> Configuração: radar.env (variáveis RADAR_DIST_*)
   +----> Dados: volume /dados, somente leitura (data/analytics)
   +----> Logs: docker logs
   +----> Health check: /_stcore/health, HEALTHCHECK a cada 30 s
   +----> Monitoramento: docker stats
```

## Reflexão final

1. **Executar e operar.** Executar é subir o contêiner. Operar é saber se ele está
   saudável, quanto consome, como descobrir por que caiu, como voltá-lo e como trocar de
   versão sem improviso. O incidente mostrou isso: o contêiner subia bem, mas caía com uso
   real.
2. **Health check.** Ele detecta de forma automática que o serviço parou de responder e
   permite reiniciar ou alertar. Mas só verifica o que pergunta: aqui ele não percebe a
   falta de dados.
3. **Logs no incidente.** Mostram o que o processo fez antes de falhar. Neste caso a
   ausência de erro no log também foi informação: indicou uma causa externa ao app,
   confirmada no `docker inspect`.
4. **Antes de mudar recursos.** O consumo real nos momentos de pico (aqui, o Recorte
   territorial), a tendência ao longo do tempo, a causa de cada falha e o custo. O limite
   veio do pico medido, com folga.
5. **Configuração retirada do código.** Os caminhos dos artefatos, agora no `radar.env`
   e com os dados num volume, e a versão do app, definida no build.
6. **IaaS e PaaS.** Na VM, a equipe faria tudo o que fez aqui, mais o sistema
   operacional, o firewall, o HTTPS e o reinício após falha do servidor. No PaaS, como o
   Replit do projeto, a plataforma assume o sistema, o HTTPS, o reinício e parte do
   monitoramento; a equipe escolhe o tamanho da instância e publica as versões.
7. **Várias instâncias.** O Streamlit mantém a sessão do usuário em memória e numa
   conexão WebSocket, então o balanceador precisaria manter cada usuário na mesma
   instância. Cada instância carregaria os dados, multiplicando o consumo de memória.
   Os logs e as métricas teriam de ser reunidos num só lugar, e a troca de versão seria
   gradual, instância por instância.
8. **Responsabilidades da equipe em serviço gerenciado.** O código, as dependências, a
   configuração, os dados e a privacidade, o controle de acesso, a escolha do tamanho do
   serviço, a validação das versões e a análise dos incidentes da aplicação.

## Achado para o Projeto Aplicado

O mesmo código do Streamlit também pode consultar `checkip.amazonaws.com` ao validar a
origem de uma conexão que não venha de `localhost`, o que pode acontecer no Replit. A
documentação de nuvem do projeto (`docs/av6/nuvem.md`, seção 4) afirma que o app não
chama serviços de terceiros. Vale a equipe verificar e, se confirmado, definir
`browser.serverAddress` na configuração do Replit.

## Checklist final

| Item | Concluído |
| --- | --- |
| Aplicação funcionando | Sim |
| Configurações externas documentadas | Sim |
| Health check validado | Sim |
| Logs consultados | Sim |
| CPU/memória observados | Sim |
| Portas analisadas | Sim |
| Incidente simulado | Sim |
| Serviço recuperado | Sim |
| Nova versão implantada | Sim |
| Rollback explicado | Sim, e ensaiado |
| RUNBOOK/README entregue | Sim |
| Diagrama entregue | Sim |
