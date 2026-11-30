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
aula. O que ficou guardado, parado, foi o contêiner e o volume `radar-enem-pg` da Aula 9
(análise dos incrementos, seção 3).

Remoção, no computador onde a Aula 9 rodou (registrar a saída em
`evidencias/03-limpeza-laboratorios.txt`):

```bash
docker ps -a --filter name=radar-enem
docker volume ls --filter name=radar-enem
docker rm -f radar-enem-pg
docker volume rm radar-enem-pg
docker ps -a --filter name=radar-enem
docker volume ls --filter name=radar-enem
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
