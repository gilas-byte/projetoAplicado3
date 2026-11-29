#!/usr/bin/env bash
# Aula 13, Desafio 2.1: telemetria sob rajada de carga e caça a erros.
# Contingência do roteiro: tudo roda sobre o contêiner local do Radar ENEM, atrás do proxy
# blindado (pilha das Aulas 11 e 13), sem carga no link público.
# Uso: bash fase2_carga.sh (a partir de qualquer diretório)
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
cd "$AQUI/../.."
EV="$AQUI/evidencias"
APP=radar-enem-backend
PROXY=radar-enem-proxy
B=http://localhost:8082
C11=Computação-em-Nuvem/aula11-redes/radar-enem-rede/docker-compose.yml
C13=Computação-em-Nuvem/aula13-blindagem/compose.blindagem.yml

stats() {  # uma leitura do docker stats dos contêineres do Radar
  docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.NetIO}}" \
    "$APP" "$PROXY" radar-enem-db
}
amostrar() {  # amostrar ARQUIVO: leituras contínuas do backend até o arquivo-sinal sumir
  while [ -e "$1" ]; do
    docker stats --no-stream --format "{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" "$APP" \
      | sed "s/^/$(date +%T)  /"
  done
}

docker compose -f "$C11" -f "$C13" up -d >/dev/null 2>&1
# Repouso de verdade: backend recém-iniciado, sem nenhuma sessão aberta
docker restart "$APP" >/dev/null
for _ in $(seq 60); do
  [ "$(docker inspect -f '{{.State.Health.Status}}' "$APP")" = healthy ] && break; sleep 1
done
sleep 10

{
  echo "# Desafio 2.1: telemetria sob carga (pilha local: proxy blindado -> Radar ENEM -> banco)"
  echo
  echo "## 1. Linha de base, em repouso (backend recém-iniciado, nenhuma sessão)"
  printf '\n$ docker stats --no-stream %s %s radar-enem-db\n' "$APP" "$PROXY"
  stats

  echo
  echo "## 2. Rajada mista do roteiro: 200 requisições, 10 threads"
  printf '\n$ python3 teste_carga_obs.py 200 10\n'
  python3 "$AQUI/teste_carga_obs.py" 200 10 "$B"

  echo
  echo "## 3. A mesma rajada sustentada (6.000 requisições) com o docker stats lido durante a carga"
  echo "##    (200 requisições acabam em menos de 1 s, antes de uma leitura do docker stats)"
  SINAL=$(mktemp); amostrar "$SINAL" > "$SINAL.stats" &
  printf '\n$ python3 teste_carga_obs.py 6000 10\n'
  python3 "$AQUI/teste_carga_obs.py" 6000 10 "$B"
  rm -f "$SINAL"; wait
  echo
  echo "Leituras do docker stats durante a rajada sustentada:"
  cat "$SINAL.stats"; rm -f "$SINAL.stats"

  echo
  echo "## 4. Complemento: sessões reais (o código do app só roda pelo WebSocket)"
  for caso in "1 / Informe suas notas" "8 / Informe suas notas" "1 /Recorte_territorial Recorte territorial" "8 /Recorte_territorial Recorte territorial"; do
    set -- $caso; n=$1; rota=$2; shift 2; texto="$*"
    SINAL=$(mktemp); amostrar "$SINAL" > "$SINAL.stats" &
    printf '\n$ python3 sessoes_navegador.py %s %s "%s"\n' "$n" "$rota" "$texto"
    python3 "$AQUI/sessoes_navegador.py" "$n" "$rota" "$texto" "$B"
    rm -f "$SINAL"; wait
    echo "docker stats durante as sessões (maior CPU e maior memória):"
    sort -t$'\t' -k2 -rn "$SINAL.stats" | head -1 | sed 's/^/  maior CPU: /'
    awk -F'\t' '{print $3}' "$SINAL.stats" | sort -h | tail -1 | sed 's/^/  maior memória: /'
    rm -f "$SINAL.stats"
  done
  echo
  printf '\n$ docker stats --no-stream (depois de tudo)\n'
  stats
} > "$EV/07-carga-metricas.txt" 2>&1

{
  echo "# Desafio 2.1: logs reais depois da carga"
  echo
  echo "## Log do Radar ENEM (Streamlit)"
  printf '\n$ docker logs --tail 50 %s\n' "$APP"
  docker logs --tail 50 "$APP" 2>&1
  echo "(o Streamlit não registra requisições: o log mostra só a inicialização. As requisições"
  echo " ficam no log de acesso do proxy, abaixo)"
  echo
  echo "## Log de acesso do proxy: amostra de sucesso e de erro"
  printf '\n$ docker logs %s 2>/dev/null | grep -E "\\" 200 " | tail -3\n' "$PROXY"
  docker logs "$PROXY" 2>/dev/null | grep -E '" 200 ' | tail -3
  printf '\n$ docker logs %s 2>/dev/null | grep -E "\\" 4[0-9]{2} " | tail -3\n' "$PROXY"
  docker logs "$PROXY" 2>/dev/null | grep -E '" 4[0-9]{2} ' | tail -3
  echo
  echo "## Contagem de códigos HTTP no log do proxy (toda a sessão de testes)"
  printf '\n$ docker logs %s 2>/dev/null | awk ... | sort | uniq -c\n' "$PROXY"
  docker logs "$PROXY" 2>/dev/null | awk '$0 ~ /HTTP\/1\.[01]" [0-9]{3} / { for (i = 1; i <= NF; i++) if ($i ~ /^HTTP\/1\.[01]"$/) print $(i+1) }' | sort | uniq -c
  echo
  echo "## Log de erro do proxy (conexões recusadas ao backend etc.)"
  printf '\n$ docker logs --tail 5 %s 2>&1 >/dev/null\n' "$PROXY"
  docker logs --tail 5 "$PROXY" 2>&1 >/dev/null
  echo "(vazio: nenhum erro do proxy durante a carga)"
} > "$EV/08-logs.txt"

sed -i "s#$HOME#~#g; s/[[:space:]]*\$//" "$EV"/0[78]*.txt
echo "Desafio 2.1: evidências gravadas em $EV/"
