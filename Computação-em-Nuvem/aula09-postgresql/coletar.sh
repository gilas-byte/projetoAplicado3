#!/usr/bin/env bash
# Laboratório da Aula 9 (PostgreSQL em contêiner) com registro das evidências.
# Roda os passos do roteiro em ordem e grava cada saída em evidencias/.
#
# Diferenças em relação ao roteiro (explicadas no aula09.md):
# - nomes radar-enem-pg (contêiner e volume), porque radar-db e radar-db-dados já
#   existiam neste computador, de outra atividade;
# - porta 127.0.0.1:5433, porque a 5432 já estava ocupada e o banco não precisa
#   ficar exposto na rede;
# - psql com -i e arquivos .sql em vez de -it e digitação, porque este terminal não é
#   interativo. A opção -a ecoa cada comando antes do resultado.
#
# Uso: bash coletar.sh   (a partir de qualquer diretório)
# Senhas: vêm de POSTGRES_PASSWORD e SENHA_LEITURA ou são geradas na execução.
# Nas evidências, os valores são gravados como ***.
set -u
cd "$(dirname "$0")"

C=radar-enem-pg            # contêiner
V=radar-enem-pg            # volume
T=radar-enem-pg-teste      # contêiner e volume descartáveis (perguntas 5 e 6)
PORTA=127.0.0.1:5433
IMG=postgres:16
EV=evidencias

# Nenhuma senha fica no código. Um volume que já existe guarda a senha da primeira
# inicialização, então gerar outra faria a conexão por TCP falhar.
if [ -z "${POSTGRES_PASSWORD:-}" ]; then
  if docker volume inspect "$V" >/dev/null 2>&1; then
    echo "O volume $V já existe. Exporte POSTGRES_PASSWORD com a senha dele ou, se os" >&2
    echo "dados puderem ser apagados: docker rm -f $C; docker volume rm $V" >&2
    exit 1
  fi
  POSTGRES_PASSWORD=$(openssl rand -hex 24) || exit 1
fi
SENHA_LEITURA=${SENHA_LEITURA:-$(openssl rand -hex 24)}
[ -n "$POSTGRES_PASSWORD" ] && [ -n "$SENHA_LEITURA" ] || { echo "Sem senha (openssl)" >&2; exit 1; }
export POSTGRES_PASSWORD SENHA_LEITURA

mascarar_evidencias() {  # roda na saída, inclusive quando o script falha
  local f t
  for f in "$EV"/*.txt; do
    [ -f "$f" ] || continue
    t=$(<"$f")
    t=${t//"$POSTGRES_PASSWORD"/'***'}
    t=${t//"$SENHA_LEITURA"/'***'}
    printf '%s\n' "$t" > "$f"
  done
}
trap mascarar_evidencias EXIT

mostrar() {
  # Imprime o comando como seria digitado e depois a saída (stdout e stderr).
  # Argumentos com espaço ou símbolos aparecem entre aspas, como seriam digitados.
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
}

sql() {
  # sql CONTÊINER BANCO ARQUIVO: roda o arquivo no psql, ecoando cada comando.
  printf '\n$ docker exec -i %s psql -U radar -d %s -a < %s\n' "$1" "$2" "$3"
  docker exec -i -e SENHA_LEITURA "$1" \
    sh -c "psql -U radar -d $2 -v senha_leitura=\"\$SENHA_LEITURA\" -a 2>&1" < "$3"
}

subir() {
  # subir CONTÊINER VOLUME [PORTA]: comando do roteiro, com nomes e porta adaptados.
  local pub=()
  [ -n "${3:-}" ] && pub=(-p "$3:5432")
  mostrar docker run -d --name "$1" \
    -e POSTGRES_USER=radar -e POSTGRES_PASSWORD -e POSTGRES_DB=radar \
    "${pub[@]}" -v "$2:/var/lib/postgresql/data" "$IMG" | sed -E 's/^[0-9a-f]{64}$/<id do contêiner>/'
}

esperar() {
  # Espera o servidor aceitar conexão TCP. Na primeira inicialização o script de
  # init sobe um servidor temporário só no socket local; ele não conta como pronto.
  for _ in $(seq 60); do
    docker exec "$1" pg_isready -q -h 127.0.0.1 -U radar -d radar && return 0
    sleep 1
  done
  echo "ERRO: $1 não ficou pronto" >&2
  return 1
}

JOIN_PERSISTENCIA="SELECT q.id, p.ano, q.assunto FROM questoes AS q JOIN provas AS p ON p.id = q.prova_id;"
SEQ="SELECT last_value AS ultimo_id_gerado FROM questoes_id_seq;"
LIMPA_LOG='s/^[0-9-]+ [0-9:.]+ [A-Z0-9]+ \[[0-9]+\] //'   # tira data e PID das linhas de log

# 1 e 2. Docker, volume e PostgreSQL ----------------------------------------------
{
  echo "# Passos 1 a 3: Docker, volume persistente e PostgreSQL"
  mostrar docker --version
  mostrar docker volume create "$V"
  subir "$C" "$V" "$PORTA"
  esperar "$C"
  mostrar docker ps --filter "name=^${C}\$" --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
  printf '\n$ docker logs %s 2>&1 | grep -E "initdb|ready to accept|listening"\n' "$C"
  docker logs "$C" 2>&1 | grep -E 'initdb|ready to accept|listening' | sed -E "$LIMPA_LOG"
  mostrar docker volume inspect "$V" --format 'Volume={{.Name}} Driver={{.Driver}} Criado={{.CreatedAt}}'
  mostrar docker inspect "$C" --format 'Montagem: {{range .Mounts}}{{.Type}} {{.Name}} -> {{.Destination}}{{end}}'
} > "$EV/01-volume-e-postgres.txt"

# 3. Tabelas, dados e consultas ---------------------------------------------------
{
  echo "# Passos 4 a 7: tabelas, dados de teste e consultas"
  sql "$C" radar sql/01-tabelas.sql
  sql "$C" radar sql/02-dados.sql
  sql "$C" radar sql/03-consultas.sql
} > "$EV/02-tabelas-e-consultas.txt"

# 4. Desafio obrigatório: persistência --------------------------------------------
{
  echo "# Passo 8: remover o contêiner, manter o volume e consultar de novo"
  mostrar docker inspect "$C" --format 'Contêiner antes: id={{slice .Id 0 12}} criado={{.Created}}'
  mostrar docker exec "$C" psql -U radar -d radar -c "$SEQ"
  mostrar docker rm -f "$C"
  mostrar docker ps -a --filter "name=^${C}\$" --format '{{.Names}}'
  echo "(nenhum contêiner com esse nome)"
  mostrar docker volume ls --filter "name=^${V}\$"
  subir "$C" "$V" "$PORTA"
  esperar "$C"
  mostrar docker inspect "$C" --format 'Contêiner depois: id={{slice .Id 0 12}} criado={{.Created}}'
  printf '\n$ docker logs %s 2>&1 | grep -E "Skipping|interrupted|not properly|redo done|ready to accept"\n' "$C"
  docker logs "$C" 2>&1 | grep -E 'Skipping|interrupted|not properly|redo done|ready to accept' | sed -E "$LIMPA_LOG"
  mostrar docker exec "$C" psql -U radar -d radar -c "$JOIN_PERSISTENCIA"
  mostrar docker exec "$C" psql -U radar -d radar -c "$SEQ"
  echo
  echo "# Complemento: o mesmo ciclo com parada limpa (docker stop antes do rm)"
  echo "# docker rm -f manda SIGKILL; docker stop manda SIGTERM e espera o PostgreSQL encerrar."
  mostrar docker stop "$C"
  printf '\n$ docker logs %s 2>&1 | grep -E "shutdown request|system is shut down"\n' "$C"
  docker logs "$C" 2>&1 | grep -E 'shutdown request|system is shut down' | sed -E "$LIMPA_LOG"
  mostrar docker rm "$C"
  subir "$C" "$V" "$PORTA"
  esperar "$C"
  printf '\n$ docker logs %s 2>&1 | grep -E "Skipping|interrupted|not properly|redo done|ready to accept"\n' "$C"
  docker logs "$C" 2>&1 | grep -E 'Skipping|interrupted|not properly|redo done|ready to accept' | sed -E "$LIMPA_LOG"
  mostrar docker exec "$C" psql -U radar -d radar -c "$JOIN_PERSISTENCIA"
  mostrar docker exec "$C" psql -U radar -d radar -c "$SEQ"
} > "$EV/03-persistencia.txt"

# 5. Desafios A a D ----------------------------------------------------------------
{
  echo "# Desafios A (filtro), B (atualização), C (FK) e D (NOT NULL), mais CHECK e DELETE"
  sql "$C" radar sql/04-desafios-a-d.sql
} > "$EV/04-desafios-a-d.txt"

# 6. Desafio E: backup lógico e restauração ----------------------------------------
{
  echo "# Desafio E: backup lógico com pg_dump e teste de restauração"
  printf '\n$ docker exec %s pg_dump -U radar -d radar > backup-radar.sql\n' "$C"
  docker exec "$C" pg_dump -U radar -d radar > backup-radar.sql
  printf '\n$ ls -lh backup-radar.sql\n'
  ls -lh backup-radar.sql | awk '{print $1, $5, $NF}'
  printf '\n$ grep -E "^(CREATE TABLE|ALTER TABLE ONLY|COPY|    ADD CONSTRAINT)" backup-radar.sql\n'
  grep -E '^(CREATE TABLE|ALTER TABLE ONLY|COPY|    ADD CONSTRAINT)' backup-radar.sql
  echo
  echo "# Um backup só vale se restaurar: banco novo no mesmo servidor, carregado do arquivo"
  mostrar docker exec "$C" createdb -U radar radar_restaurado
  printf '\n$ docker exec -i %s psql -U radar -d radar_restaurado -q -v ON_ERROR_STOP=1 < backup-radar.sql\n' "$C"
  docker exec -i "$C" psql -U radar -d radar_restaurado -q -v ON_ERROR_STOP=1 < backup-radar.sql 2>&1
  echo "(sem mensagem de erro; as linhas acima são retornos de funções que o próprio dump chama)"
  mostrar docker exec "$C" psql -U radar -d radar_restaurado -c "$JOIN_PERSISTENCIA"
  mostrar docker exec "$C" dropdb -U radar radar_restaurado
} > "$EV/05-desafio-e-backup.txt"

# 7. Desafio F: tabela assuntos -----------------------------------------------------
{
  echo "# Desafio F: tabela assuntos ligada a questoes"
  sql "$C" radar sql/05-desafio-f-assuntos.sql
} > "$EV/06-desafio-f-assuntos.txt"

# 8. Desafio G: segurança -------------------------------------------------------------
{
  echo "# Desafio G: o que a configuração do roteiro expõe"
  echo
  echo "## Porta publicada (roteiro: 5432 em todas as interfaces; aqui só localhost)"
  mostrar docker port "$C"
  echo
  echo "## A senha fica legível para quem acessa o Docker"
  printf '\n$ docker inspect %s --format "{{range .Config.Env}}{{println .}}{{end}}" | grep POSTGRES\n' "$C"
  docker inspect "$C" --format '{{range .Config.Env}}{{println .}}{{end}}' | grep POSTGRES
  echo
  echo "## O usuário do roteiro é superusuário"
  mostrar docker exec "$C" psql -U radar -d radar -c "SELECT rolname, rolsuper, rolcreaterole, rolcreatedb FROM pg_roles WHERE rolname = 'radar';"
  echo
  echo "## Regras de autenticação da imagem oficial"
  echo "## Dentro do contêiner (socket e 127.0.0.1) não há senha (trust); de fora, scram-sha-256"
  mostrar docker exec "$C" psql -U radar -d radar -c "SELECT type, database, user_name, address, auth_method FROM pg_hba_file_rules WHERE error IS NULL;"
  echo
  echo "## Quem entra no contêiner não precisa de senha: a senha errada é aceita"
  mostrar docker exec -e PGPASSWORD=senha_errada "$C" psql -h 127.0.0.1 -U radar -d radar -c "SELECT 1 AS conectou;"
  echo
  echo "## De fora, pela porta publicada, a senha é exigida"
  echo "## (cliente psql num contêiner descartável que usa a rede do hospedeiro)"
  mostrar docker run --rm --network host -e PGPASSWORD=senha_errada "$IMG" psql -h 127.0.0.1 -p 5433 -U radar -d radar -c "SELECT 1 AS conectou;"
  PGPASSWORD="$POSTGRES_PASSWORD" mostrar docker run --rm --network host -e PGPASSWORD "$IMG" psql -h 127.0.0.1 -p 5433 -U radar -d radar -c "SELECT 1 AS conectou;"
  echo
  echo "## Papel de menor privilégio para uma aplicação que só lê"
  sql "$C" radar sql/06-desafio-g-papel-leitura.sql
} > "$EV/07-desafio-g-seguranca.txt"

# 9. Perguntas 5 e 6: volume removido e recuperação pelo backup ------------------------
{
  echo "# Perguntas 5 e 6: o que acontece se o volume for removido"
  echo "# Feito com contêiner e volume descartáveis ($T), sem tocar em $V."
  mostrar docker volume create "$T"
  subir "$T" "$T"
  esperar "$T"
  printf '\n$ docker exec -i %s psql -U radar -d radar -q < backup-radar.sql\n' "$T"
  docker exec -i "$T" psql -U radar -d radar -q < backup-radar.sql 2>&1
  mostrar docker exec "$T" psql -U radar -d radar -c "SELECT count(*) AS questoes FROM questoes;"
  echo
  echo "## Remover o contêiner E o volume, e subir de novo com o mesmo nome de volume"
  mostrar docker rm -f "$T"
  mostrar docker volume rm "$T"
  mostrar docker volume create "$T"
  subir "$T" "$T"
  esperar "$T"
  mostrar docker exec "$T" psql -U radar -d radar -c "SELECT count(*) AS questoes FROM questoes;"
  echo
  echo "## Recuperação: só é possível porque existe o backup-radar.sql fora do volume"
  printf '\n$ docker exec -i %s psql -U radar -d radar -q < backup-radar.sql\n' "$T"
  docker exec -i "$T" psql -U radar -d radar -q < backup-radar.sql 2>&1
  mostrar docker exec "$T" psql -U radar -d radar -c "$JOIN_PERSISTENCIA"
  echo
  echo "## Limpeza do teste"
  mostrar docker rm -f "$T"
  mostrar docker volume rm "$T"
} > "$EV/08-volume-removido.txt"

echo "Evidências gravadas em $EV/. O contêiner $C e o volume $V continuam ativos."
