# RUNBOOK: Radar ENEM em contêiner

Procedimentos de operação do Radar ENEM em Docker (laboratório da Aula 7 de Computação em
Nuvem). Todos os comandos partem da raiz do repositório.

## Descrição

O Radar ENEM é o aplicativo Streamlit do Projeto Aplicado. Ele compara as notas
informadas pelo usuário com distribuições agregadas do ENEM de 2019 a 2022. O serviço em
execução é um único contêiner, `radar-enem`, criado a partir da imagem `radar-enem-app`.
Não há banco de dados nem outro serviço.

A publicação oficial do projeto continua no Replit (`.replit`). Este runbook cobre só o
contêiner.

## Pré-requisitos

- Docker Engine (testado com o 29.1.3).
- 2 GB de memória livre para o contêiner (ver "Recursos").
- Os artefatos agregados em `data/analytics/`. Eles não estão no Git
  (`docs/privacidade.md`, R1). Peça ao PO os arquivos `dist_notas.parquet`,
  `dist_exata.parquet` e `dist_territorial.parquet`, mais `dist_equidade.parquet` e
  `dist_capital.parquet` para as páginas desses módulos.
- Nunca faça commit desses arquivos e não os coloque na imagem.

## Configuração

A configuração fica em `Computação-em-Nuvem/aula07-producao/radar.env`, passada com
`--env-file`. Não há credenciais: o app não usa senha, token nem banco.

| Variável | Valor | Para que serve |
| --- | --- | --- |
| `RADAR_DIST_NOTAS` | `/dados/dist_notas.parquet` | Histograma da página Início |
| `RADAR_DIST_EXATA` | `/dados/dist_exata.parquet` | Percentil da página Início |
| `RADAR_DIST_TERRITORIAL` | `/dados/dist_territorial.parquet` | Página Recorte territorial |
| `RADAR_DIST_EQUIDADE` | `/dados/dist_equidade.parquet` | Página Equidade socioeconômica |
| `RADAR_DIST_CAPITAL` | `/dados/dist_capital.parquet` | Página Capital escolar familiar |
| `STREAMLIT_BROWSER_SERVER_ADDRESS` | `localhost` | Evita que o Streamlit consulte `checkip.amazonaws.com` no início |
| `RADAR_VERSAO` | definida no build | Versão mostrada no rodapé (não vai no `radar.env`) |

## Recursos

| Recurso | Valor | Motivo |
| --- | --- | --- |
| Memória | `--memory 1536m` | Pico medido de 1,14 GiB com o Recorte territorial aberto; com 512 MB o contêiner é encerrado (incidente da Aula 7) |
| Reinício | `--restart unless-stopped` | Volta sozinho se o processo cair |

## Inicialização

```bash
docker build --build-arg RADAR_VERSAO=v3 -t radar-enem-app:v3 .
docker run -d --name radar-enem \
  -p 127.0.0.1:5000:8501 \
  --env-file Computação-em-Nuvem/aula07-producao/radar.env \
  -v "$PWD/data/analytics:/dados:ro" \
  --memory 1536m --restart unless-stopped \
  radar-enem-app:v3
```

Abra http://localhost:5000. A primeira abertura do Recorte territorial leva alguns
segundos.

## Health check

```bash
curl http://localhost:5000/_stcore/health     # resposta esperada: ok (HTTP 200)
docker ps --filter name=radar-enem            # STATUS esperado: Up ... (healthy)
```

A imagem tem `HEALTHCHECK` a cada 30 s no mesmo endereço.

**Limite:** o health check só confirma que o servidor responde. Ele continua `ok` mesmo
sem os artefatos; nesse caso, a página mostra "Artefato do módulo ausente". Depois de
subir, abra as páginas para conferir.

## Logs

```bash
docker logs radar-enem              # tudo
docker logs -f --tail 50 radar-enem # acompanhar
```

O início normal registra `Uvicorn server started on 0.0.0.0:8501` e
`URL: http://localhost:8501`. O app não registra o que o usuário digita (R6).

## Monitoramento

```bash
docker stats radar-enem                 # contínuo
docker stats --no-stream radar-enem     # uma leitura
```

Referência do laboratório: cerca de 64 MiB logo após subir, 154 MiB com a página Início
aberta e 1,14 GiB com o Recorte territorial. Acima de 80% do limite, investigue antes de
aumentar a memória.

## Recuperação

Se o serviço parar de responder, investigue antes de reiniciar:

```bash
docker ps -a --filter name=radar-enem
docker logs --tail 50 radar-enem
docker inspect radar-enem --format 'Status={{.State.Status}} Exit={{.State.ExitCode}} OOM={{.State.OOMKilled}} Fim={{.State.FinishedAt}}'
```

| Sinal | Causa provável | Ação |
| --- | --- | --- |
| `Exited (137)` e `OOMKilled=true` | Falta de memória | Recriar com limite maior (seção Inicialização) |
| `Exited` com erro no log | Falha do app | Corrigir; se veio de uma versão nova, fazer rollback |
| `Up` mas página com "Artefato ausente" | Volume de dados errado ou vazio | Conferir `data/analytics/` e o `-v` |
| Sem contêiner listado | Contêiner removido | Recriar (seção Inicialização) |

Para só religar um contêiner parado: `docker start radar-enem`.

## Atualização

1. Altere o código e rode os testes dentro da imagem atual:
   ```bash
   docker run --rm -e PYTHONDONTWRITEBYTECODE=1 -v "$PWD:/repo:ro" -w /repo \
     --entrypoint python radar-enem-app:v3 -m unittest discover -s tests
   ```
2. Gere a nova imagem com uma tag nova (não sobrescreva a anterior):
   `docker build --build-arg RADAR_VERSAO=v4 -t radar-enem-app:v4 .`
3. Troque o contêiner: `docker stop radar-enem && docker rm radar-enem`, depois o
   `docker run` da seção Inicialização com a tag nova.
4. Valide: health check, `docker ps` com `healthy` e o rodapé mostrando a versão nova.

**Rollback:** repita o passo 3 com a tag anterior (por exemplo, `radar-enem-app:v3`).
Não é preciso rebuild, porque a imagem anterior continua no Docker.

## Portas

| Porta | Onde | Finalidade |
| --- | --- | --- |
| 8501 | Dentro do contêiner | Servidor do Streamlit (HTTP e WebSocket) |
| 5000 | Hospedeiro, só `127.0.0.1` | Acesso do navegador no laboratório |

Em uma VM na nuvem, a porta 5000 continuaria interna. O acesso público seria pela 443
(HTTPS), por um proxy reverso com certificado, e o firewall liberaria só a 443 e a 22
(administração, restrita ao IP da equipe).

## Encerramento

```bash
docker stop radar-enem && docker rm radar-enem
```
