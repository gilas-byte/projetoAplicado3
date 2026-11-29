#!/usr/bin/env bash
# Laboratório da Aula 11 (redes Docker) com o Radar ENEM real, gravando as evidências.
#
# Pré-requisitos: imagem radar-enem-app:v3 (Aula 7), artefatos em data/analytics/,
# radar-enem-rede/.env (gerado por este script se faltar a senha) e Playwright
# no Python do hospedeiro (para navegar_pelo_proxy.py).
#
# Diferenças em relação ao roteiro: ver o cabeçalho do docker-compose.yml e o aula11.md.
# O terminal usado não é interativo, então os "docker exec -it" e "docker run -it" do
# roteiro rodam sem -it.
#
# Uso: bash coletar.sh   (a partir de qualquer diretório; derruba e recria a pilha)
set -u
cd "$(dirname "$0")"

P=radar-enem-rede                 # projeto Compose
FRONT=${P}_frontend-net
BACK=${P}_backend-net
PROXY=radar-enem-proxy
APP=radar-enem-backend
DB=radar-enem-db
URL=http://localhost:8082
EV=evidencias
ENV_LAB=radar-enem-rede/.env
if ! grep -q '^POSTGRES_PASSWORD=..*' "$ENV_LAB" 2>/dev/null; then
  SENHA=$(openssl rand -hex 24) || exit 1
  (umask 077; printf 'POSTGRES_PASSWORD=%s\n' "$SENHA" > "$ENV_LAB")
fi
set -a; . "$ENV_LAB"; set +a
export PGPASSWORD=$POSTGRES_PASSWORD   # repassada ao bastion com -e PGPASSWORD, sem aparecer no comando

mostrar() {
  # Imprime o comando como seria digitado e depois a saída (stdout e stderr) e o código.
  local a linha='$'
  for a in "$@"; do
    if [[ $a =~ ^[A-Za-z0-9_./:=@%+,-]+$ ]]; then
      linha+=" $a"
    elif [[ $a != *\"* && $a != *\$* && $a != *\`* ]]; then
      linha+=" \"$a\""
    else
      linha+=" '${a//\'/\'\\\'\'}'"
    fi
  done
  printf '\n%s\n' "$linha"
  "$@" 2>&1
  printf '[saída %s]\n' "$?"
}

compose() { (cd radar-enem-rede && docker compose "$@"); }

# Pilha limpa a cada execução (só a deste projeto; a de 05/11 tem outro nome).
compose down --remove-orphans >/dev/null 2>&1
docker network rm frontend-net backend-net >/dev/null 2>&1

# Passo 1: redes manuais ------------------------------------------------------------
{
  echo "# Passo 1: criação manual das redes"
  echo
  echo "## Com as sub-redes do roteiro: recusado, pois as redes de 05/11 já usam essas faixas"
  mostrar docker network create --driver bridge --subnet 172.20.10.0/24 frontend-net
  mostrar docker network ls --filter name=radar-enem-network --format "{{.Name}}"
  echo
  echo "## Com as sub-redes adaptadas (mesmos finais, 172.23.x)"
  mostrar docker network create --driver bridge --subnet 172.23.10.0/24 frontend-net
  mostrar docker network create --driver bridge --internal --subnet 172.23.20.0/24 backend-net
  mostrar docker network ls --filter name=frontend-net --filter name=backend-net
  mostrar docker network inspect backend-net --format "Nome={{.Name}} Driver={{.Driver}} Internal={{.Internal}} IPAM={{json .IPAM.Config}}"
  mostrar docker network rm frontend-net backend-net
} | sed -E 's/^[0-9a-f]{64}$/<id da rede>/' > "$EV/01-passo1-redes-manuais.txt"

# Passo 2 e 3: Compose ----------------------------------------------------------------
{
  echo "# Passos 2 e 3: docker compose up -d (pasta radar-enem-rede)"
  printf '\n$ docker compose up -d\n'
  compose up -d 2>&1
  mostrar docker ps --filter "label=com.docker.compose.project=$P" --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
} > "$EV/02-compose-up.txt"

# Captura 1: inspeção da rede interna ------------------------------------------------
{
  echo "# Captura 1: docker network inspect $BACK"
  mostrar docker network inspect "$BACK"
} > "$EV/03-inspect-backend-net.txt"

# Passo 5: testes de isolamento --------------------------------------------------------
{
  echo "# Passo 5: testes de acesso e isolamento"
  echo
  echo "## Teste 1: acesso externo pelo proxy (porta 8082 do hospedeiro)"
  printf '\n$ curl -s -i %s/_stcore/health\n' "$URL"
  curl -s -i "$URL/_stcore/health" | grep -vi '^set-cookie'
  printf '\n[saída %s]\n' "$?"
  printf '\n$ curl -s %s/ | grep -o "<title>.*</title>"\n' "$URL"
  curl -s "$URL/" | grep -o '<title>.*</title>'
  printf '\n$ python3 navegar_pelo_proxy.py %s captura-app-pelo-proxy.png\n' "$URL"
  python3 navegar_pelo_proxy.py "$URL" captura-app-pelo-proxy.png 2>&1
  printf '[saída %s]\n' "$?"
  echo
  echo "## Teste 2: proxy -> banco (deve falhar)"
  mostrar docker exec "$PROXY" ping -c 2 -W 2 radar-db
  mostrar docker exec "$PROXY" ping -c 2 -W 2 172.23.20.50
  mostrar docker exec "$PROXY" nc -zv -w 3 172.23.20.50 5432
  echo
  echo "## Teste 3: backend -> banco (deve funcionar)"
  echo "## A imagem do Radar ENEM (python:3.12-slim) não tem ping nem nc; o teste usa getent e Python."
  mostrar docker exec "$APP" getent hosts radar-db
  mostrar docker exec "$APP" python -c "import socket; s = socket.create_connection(('radar-db', 5432), timeout=3); print('conectou em', s.getpeername())"
  echo
  echo "## Extra: o banco não tem saída para a internet (backend-net internal)"
  mostrar docker exec "$DB" ping -c 2 -W 2 8.8.8.8
  echo
  echo "## Extra: nenhuma porta do banco publicada no hospedeiro..."
  mostrar docker port "$DB"
  echo "(vazio: nenhuma porta publicada)"
  mostrar docker port "$PROXY"
  echo
  echo "## ...mas o próprio hospedeiro está ligado à ponte da rede interna e alcança o banco"
  mostrar ip -br addr show to 172.23.20.0/24
  mostrar python3 -c "import socket; s = socket.create_connection(('172.23.20.50', 5432), timeout=3); print('hospedeiro conectou em', s.getpeername())"
} > "$EV/04-passo5-testes-isolamento.txt"

# Desafio 1: DNS --------------------------------------------------------------------------
{
  echo "# Desafio 1: DNS interno do Docker"
  mostrar docker exec "$PROXY" cat /etc/resolv.conf
  echo
  echo "## Comandos do roteiro. O nslookup do BusyBox junta o domínio de busca do hospedeiro"
  echo "## ao nome e falha até para radar-backend:"
  mostrar docker exec "$PROXY" nslookup radar-backend
  mostrar docker exec "$PROXY" nslookup radar-db
  echo
  echo "## Com o nome absoluto (ponto final), sem domínio de busca:"
  mostrar docker exec "$PROXY" nslookup radar-backend.
  mostrar docker exec "$PROXY" nslookup radar-db.
  echo
  echo "## O mesmo DNS (127.0.0.11) responde diferente conforme a rede de quem pergunta:"
  mostrar docker exec "$APP" getent hosts radar-db
  mostrar docker exec "$APP" getent hosts radar-proxy
  mostrar docker exec "$DB" getent hosts radar-proxy
} > "$EV/05-desafio1-dns.txt"

# Desafio 2: interfaces e rotas do backend -------------------------------------------------
{
  echo "# Desafio 2: interfaces e tabela de rotas do backend (multi-homed)"
  echo "# A imagem do Radar ENEM não tem o comando ip. Um contêiner nginx:alpine descartável"
  echo "# entra no MESMO namespace de rede do backend (--network container:...) e mostra as"
  echo "# interfaces e rotas dele."
  mostrar docker run --rm --network "container:$APP" nginx:alpine ip addr show
  mostrar docker run --rm --network "container:$APP" nginx:alpine ip route show
  echo
  echo "## Conferência sem contêiner auxiliar: a tabela de rotas do kernel, lida pelo próprio backend"
  mostrar docker exec "$APP" cat /proc/net/route
  echo
  echo "## Os gateways de cada rede (a interna não tem rota de saída)"
  mostrar docker network inspect "$FRONT" "$BACK" --format "{{.Name}} Internal={{.Internal}} Gateway={{range .IPAM.Config}}{{.Gateway}}{{end}}"
} > "$EV/06-desafio2-rotas.txt"

# Desafio 3: queda de rota e 502 ----------------------------------------------------------
pedir() {
  # Acessa o app pelo proxy e mostra o código HTTP e o tempo de resposta.
  printf '\n$ curl -s -o /dev/null -w "HTTP %%{http_code} em %%{time_total}s\\n" --max-time 60 %s/\n' "$URL"
  curl -s -o /dev/null -w 'HTTP %{http_code} em %{time_total}s\n' --max-time 60 "$URL/"
}
erro_proxy() {
  # Última falha de conexão registrada no log de erro do Nginx.
  printf '\n$ docker logs --tail 6 %s 2>&1 | grep -o "connect() failed.*upstream: \\"[^\\"]*\\"" | tail -1\n' "$PROXY"
  docker logs --tail 6 "$PROXY" 2>&1 | grep -o 'connect() failed.*upstream: "[^"]*"' | tail -1
}
{
  echo "# Desafio 3: desconectar a interface pública do backend com o app rodando"
  pedir
  mostrar docker network disconnect "$FRONT" "$APP"
  printf '\n$ curl -s -i --max-time 60 %s/ | head -5\n' "$URL"
  curl -s -i --max-time 60 "$URL/" | head -5
  erro_proxy
  pedir
  echo
  echo "## Restaurar sem reiniciar contêiner, com o comando do roteiro (mesmo IP)"
  mostrar docker network connect --ip 172.23.10.20 "$FRONT" "$APP"
  pedir
  mostrar docker inspect "$APP" --format "{{.State.Status}} desde {{.State.StartedAt}} (reinícios: {{.RestartCount}})"
  echo
  echo "## Mas o nome do serviço sumiu da frontend-net: o Compose cria o apelido radar-backend"
  echo "## ao subir, e o docker network connect não o recoloca. O Nginx segue funcionando com o"
  echo "## IP guardado na memória, mas não recarregaria nem reiniciaria com esta configuração."
  mostrar docker exec "$PROXY" getent hosts radar-backend
  mostrar docker exec "$PROXY" nginx -t
  echo
  echo "## Correção: reconectar informando também o apelido"
  mostrar docker network disconnect "$FRONT" "$APP"
  mostrar docker network connect --ip 172.23.10.20 --alias radar-backend "$FRONT" "$APP"
  mostrar docker exec "$PROXY" getent hosts radar-backend
  mostrar docker exec "$PROXY" nginx -t
  pedir
  echo
  echo "## Complemento: reconectar sem --ip. O backend volta com outro IP, mas o Nginx"
  echo "## resolveu o nome só ao iniciar e continua mandando para o IP antigo."
  mostrar docker network disconnect "$FRONT" "$APP"
  mostrar docker network connect --alias radar-backend "$FRONT" "$APP"
  mostrar docker exec "$PROXY" getent hosts radar-backend
  pedir
  erro_proxy
  mostrar docker exec "$PROXY" nginx -s reload
  sleep 1
  pedir
  echo
  echo "## Volta ao IP do plano (172.23.10.20)"
  mostrar docker network disconnect "$FRONT" "$APP"
  mostrar docker network connect --ip 172.23.10.20 --alias radar-backend "$FRONT" "$APP"
  mostrar docker exec "$PROXY" nginx -s reload
  sleep 1
  pedir
} > "$EV/07-desafio3-502.txt"

# Desafio 4: bastion --------------------------------------------------------------------------
{
  echo "# Desafio 4: acesso administrativo por contêiner efêmero na backend-net (bastion)"
  echo "# A senha vem do .env pela variável PGPASSWORD (-e sem valor repassa a do terminal)."
  mostrar docker run --rm --network "$BACK" -e PGPASSWORD postgres:15-alpine psql -h 172.23.20.50 -U radar_admin -d radarenem -c '\l'
  mostrar docker run --rm --network "$BACK" -e PGPASSWORD postgres:15-alpine psql -h radar-db -U radar_admin -d radarenem -c "SELECT current_user, inet_server_addr() AS ip_do_banco, inet_client_addr() AS ip_do_bastion;"
  echo
  echo "## O mesmo contêiner na frontend-net não encontra o banco"
  mostrar docker run --rm --network "$FRONT" -e PGPASSWORD postgres:15-alpine psql -h radar-db -U radar_admin -d radarenem -c "SELECT 1;"
  mostrar docker run --rm --network "$FRONT" -e PGPASSWORD -e PGCONNECT_TIMEOUT=5 postgres:15-alpine psql -h 172.23.20.50 -U radar_admin -d radarenem -c "SELECT 1;"
} > "$EV/08-desafio4-bastion.txt"

# Comparação: nginx.conf do roteiro com o Streamlit -------------------------------------------
{
  echo "# Comparação: o nginx.conf do roteiro (sem cabeçalhos de WebSocket) na frente do Streamlit"
  echo "# Proxy temporário na porta 8083, mesma rede frontend-net."
  mostrar docker run -d --name radar-enem-proxy-roteiro --network "$FRONT" -p 127.0.0.1:8083:80 \
    -v "$PWD/radar-enem-rede/roteiro/nginx-roteiro.conf:/etc/nginx/conf.d/default.conf:ro" nginx:alpine
  for _ in $(seq 20); do curl -s -o /dev/null http://localhost:8083/_stcore/health && break; sleep 0.5; done
  printf '\n$ curl -s -o /dev/null -w "HTTP %%{http_code}\\n" http://localhost:8083/_stcore/health\n'
  curl -s -o /dev/null -w 'HTTP %{http_code}\n' http://localhost:8083/_stcore/health
  printf '\n$ python3 navegar_pelo_proxy.py http://localhost:8083 captura-proxy-do-roteiro.png\n'
  python3 navegar_pelo_proxy.py http://localhost:8083 captura-proxy-do-roteiro.png 2>&1
  printf '[saída %s]\n' "$?"
  printf '\n$ docker logs radar-enem-proxy-roteiro 2>&1 | grep -c "GET /_stcore/stream HTTP/1.1\\" 200"\n'
  docker logs radar-enem-proxy-roteiro 2>&1 | grep -c 'GET /_stcore/stream HTTP/1.1" 200'
  echo "(pedidos de WebSocket respondidos como HTTP comum, 200, em vez de 101 Switching Protocols)"
  printf '\n$ docker logs %s 2>&1 | grep -c "GET /_stcore/stream HTTP/1.1\\" 101"\n' "$PROXY"
  docker logs "$PROXY" 2>&1 | grep -c 'GET /_stcore/stream HTTP/1.1" 101'
  echo "(no proxy ajustado, o mesmo pedido virou WebSocket: 101)"
  mostrar docker rm -f radar-enem-proxy-roteiro
} | sed -E 's/^[0-9a-f]{64}$/<id do contêiner>/' > "$EV/09-proxy-do-roteiro.txt"

# Oculta o domínio de busca do hospedeiro (identifica a rede privada do computador) e o
# caminho local da pasta, que aparecem em algumas saídas.
DOMINIO=$(docker exec "$PROXY" awk '/^search/ {print $2}' /etc/resolv.conf)
[ -n "$DOMINIO" ] && sed -i "s/${DOMINIO//./\\.}/<domínio-de-busca-do-hospedeiro>/g" "$EV"/*.txt
sed -i "s#$PWD#.#g; s#$HOME#~#g; s/[[:space:]]*\$//" "$EV"/*.txt

echo "Evidências gravadas em $EV/. A pilha $P continua no ar em $URL."
