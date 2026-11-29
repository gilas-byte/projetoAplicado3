#!/usr/bin/env bash
# Aula 5: roda no servidor IaaS (GitHub Codespaces), a partir de qualquer pasta do repositorio.
# Executa o diagnostico do guia, constroi a imagem, sobe o app e grava as evidencias.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
SAIDA="${SAIDA:-Computação-em-Nuvem/aula05-iaas-docker/evidencias/servidor.txt}"

for f in dist_notas dist_exata; do
  [ -f "data/analytics/$f.parquet" ] || { echo "Falta data/analytics/$f.parquet (veja o README.md)"; exit 1; }
done
mkdir -p "$(dirname "$SAIDA")"

rodar() { printf '\n$ %s\n' "$*"; "$@"; }

{
  date '+Coleta de %d/%m/%Y %H:%M'
  rodar cat /etc/os-release
  rodar free -h
  rodar df -h /
  rodar sudo -n apt-get update -y || echo "apt-get update falhou; a coleta continua"
  rodar docker --version
  rodar docker build -q -t radar-enem-app .
  rodar docker run -d -p 8080:8501 -v "$PWD/data/analytics:/app/data/analytics:ro" \
    --name radar-container radar-enem-app
  rodar curl -fsS --retry 30 --retry-delay 1 --retry-all-errors http://localhost:8080/_stcore/health
  echo
  rodar docker ps
  rodar docker stats --no-stream radar-container
} 2>&1 | tee "$SAIDA"

echo
read -rp "Abra a porta 8080, visite Inicio e Recorte territorial, tire os prints e tecle Enter... "
{ rodar docker ps; rodar docker stats --no-stream radar-container; } 2>&1 | tee -a "$SAIDA"
echo "Evidencias em $SAIDA. Para encerrar: docker stop radar-container && docker rm radar-container"
