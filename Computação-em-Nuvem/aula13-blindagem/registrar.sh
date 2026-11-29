#!/usr/bin/env bash
# Diário do plantão (Desafio 2.2): executa um comando e grava hora, comando e saída no relatório
# do incidente. Uso: bash registrar.sh "comentário" comando [argumentos...]
#                    bash registrar.sh "comentário"          (só anota, sem comando)
AQUI=$(cd "$(dirname "$0")" && pwd)
LOG="$AQUI/evidencias/09-incidente.txt"
nota=$1; shift
{
  printf '\n[%s] %s\n' "$(date +%T)" "$nota"
  if [ $# -gt 0 ]; then
    linha='$'
    for a in "$@"; do
      if [[ $a =~ ^[A-Za-z0-9_./:=@%+,-]+$ ]]; then linha+=" $a"; else linha+=" '$a'"; fi
    done
    printf '%s\n' "$linha"
    "$@" 2>&1
    printf '[saída %s]\n' "$?"
  fi
} | tee -a "$LOG"
