# Limpeza de recursos ociosos (item 18)

Checklist Unificado de Computação em Nuvem, item 18: limpeza de recursos ociosos, com captura
do painel ou lista dos recursos ativos. Conferência de 30/11/2026.

## 1. Recursos ativos na nuvem (Replit)

| Recurso | Espaço de trabalho | Situação | Justificativa | Evidência |
| --- | --- | --- | --- | --- |
| Publicação do Radar ENEM (Reserved VM compartilhada, 0,5 vCPU, 2 GiB, South America) | "Projeto Aplicado 3 - Radar Enem" | **Ativa, necessária** | É o produto; fica no ar até o fim da avaliação de Nuvem (DL-11) | Prints 01 e 09 |
| Ambiente de desenvolvimento do projeto | "Projeto Aplicado 3 - Radar Enem" | Parado ("Seu app não está em execução"); 0 hora de computação de desenvolvimento no ciclo | Só é ligado para preparar uma republicação | Print 08 |
| Banco de dados, armazenamento de objetos, domínios próprios, segredos | — | **Não criados** | O produto não usa | Prints 03 e 08 (armazenamento US$ 0) |
| Publicação Autoscale "Neo Trajetória" | Pessoal do PO | Ativa | **Outro projeto do PO, fora do escopo do Radar ENEM**; aparece aqui só porque divide a mesma conta e os mesmos créditos | Print 09 |

Na conta, o único recurso cobrado do Radar ENEM é a VM da publicação. Não há recurso
ocioso do projeto na nuvem.

## 2. Laboratórios das aulas (computadores da equipe)

Os laboratórios de Docker, PostgreSQL, rede em camadas e Nginx (Aulas 5 a 13) rodaram nos
computadores da equipe, nunca numa conta de nuvem paga, e foram desligados ao fim de cada
aula. Inventário de 30/11/2026, no computador onde as Aulas 9 e 11 rodaram (`docker ps -a`,
`docker volume ls` e `docker network ls`):

| Recurso | Origem | Situação | Ação |
| --- | --- | --- | --- |
| Contêiner `radar-enem-pg` (`postgres:16`) e volume `radar-enem-pg` | Aula 9 (`aula09-postgresql/aula09.md`) | Parado desde 29/11 | Removidos |
| Contêineres `radar-proxy`, `radar-backend` e `radar-db` (este com um volume anônimo, `8b7a45e7…`) | Primeira execução do roteiro da Aula 11, em 05/11: projeto Compose `radar-enem-network`, fora do repositório (`aula11-redes/aula11.md`, seção 1) | Parados desde 05/11 | Removidos, com o volume anônimo |
| Redes `radar-enem-network_frontend-net` e `radar-enem-network_backend-net` | Mesma execução de 05/11 | Sem contêiner ativo | Removidas |
| Volume `radar-db-dados` | Outra atividade, anterior à disciplina (criado em 15/10; `aula09-postgresql/aula09.md`, linha 26) | Sem contêiner | **Mantido**: não é recurso do Radar ENEM; aparece na listagem só por causa do nome |

A execução da Aula 11 versionada no repositório (projeto `radar-enem-rede`, contêineres
`radar-enem-proxy`, `radar-enem-backend` e `radar-enem-db`) e as das Aulas 12 e 13 já não
deixaram contêineres nem redes.

Remoção feita em 30/11/2026 com os comandos abaixo, executados com `bash -x`; a saída completa,
com cada comando antes do resultado, está em
[`evidencias/03-limpeza-laboratorios.txt`](evidencias/03-limpeza-laboratorios.txt). Ao fim,
não restou contêiner `radar*` nem rede `radar-enem*`, e o único volume `radar*` é o
`radar-db-dados`, mantido de propósito.

```bash
# Antes
docker ps -a --filter name=radar
docker volume ls --filter name=radar
docker network ls --filter name=radar-enem

# Aula 9
docker rm -f radar-enem-pg
docker volume rm radar-enem-pg

# Aula 11, execução de 05/11 (-v remove também o volume anônimo do radar-db)
docker rm -f -v radar-proxy radar-backend radar-db
docker network rm radar-enem-network_frontend-net radar-enem-network_backend-net

# Depois: nenhum contêiner, só o volume radar-db-dados e nenhuma rede
docker ps -a --filter name=radar
docker volume ls --filter name=radar
docker network ls --filter name=radar-enem
docker volume inspect 8b7a45e70571c1dbeeb98485b493c41179568ac4bebfd8a02e4b4ed6791326da || echo "volume anônimo do radar-db removido"
```

## 3. Repositório: branches já integradas

Em 30/11/2026, o repositório tinha 37 branches: a `main`, 35 já integradas à `main` e uma
branch de reversão nunca integrada (`revert-28-docs-av4-capitulo-territorial`, de 15/11,
obsoleta). Todas as versões ficam preservadas pelas tags (`v1.0-beta`, `v1.0`, `v1.0.1` e as
três `av4-*`) e pelo histórico dos PRs. A exclusão das branches integradas não perde nenhum
commit e é feita depois do merge do PR da entrega final:

```bash
git fetch --prune origin
git branch -r --merged origin/main | grep -v -E "origin/(main|HEAD)" | sed 's#origin/##' | xargs -n 10 git push origin --delete
git push origin --delete revert-28-docs-av4-capitulo-territorial
```

## 4. Depois da avaliação

O encerramento (parar a publicação no Replit, desativar o workflow "Monitor da publicação" e
registrar numa DL) está em `RUNBOOK.md`, seção 12.
