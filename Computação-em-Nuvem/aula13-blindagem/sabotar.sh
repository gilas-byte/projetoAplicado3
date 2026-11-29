#!/usr/bin/env bash
# Aula 13, Desafio 2.2: o "sabotador". Sorteia e injeta UMA falha no Radar ENEM sem dizer qual.
# A escolha fica lacrada em evidencias/.sabotagem até o plantonista recuperar o serviço.
#   A: queda de rede, backend desconectado da frontend-net (502 no proxy)
#   B: congelamento, contêiner do backend pausado (timeout)
#   C: falta de memória, limite do backend reduzido abaixo do uso atual (OOM)
# Uso: bash sabotar.sh   (não imprime nada além de "falha injetada")
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
APP=radar-enem-backend
FALHA=$(printf 'A\nB\nC\n' | shuf -n 1 --random-source=/dev/urandom)
case "$FALHA" in
  A) docker network disconnect radar-enem-rede_frontend-net "$APP" ;;
  B) docker pause "$APP" ;;
  C) docker update --memory 200m --memory-swap 200m "$APP" ;;
esac >/dev/null 2>&1
printf '%s %s\n' "$(date +%T)" "$FALHA" > "$AQUI/evidencias/.sabotagem"
echo "falha injetada"
