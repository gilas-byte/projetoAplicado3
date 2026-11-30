#!/usr/bin/env bash
# Etapa 3 da Aula 12: auditoria de segurança do repositório e do app Radar ENEM.
# Grava as evidências em evidencias/. Só lê o repositório; o único contêiner que cria
# (radar-enem-auditoria, porta 127.0.0.1:8084) é removido no fim.
#
# Pré-requisitos: imagem radar-enem-app:v3 (Aula 7) e artefatos em data/analytics/.
# Uso: bash auditar.sh   (a partir de qualquer diretório)
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
cd "$AQUI/../.."                     # raiz do repositório
EV="$AQUI/evidencias"
C=radar-enem-auditoria
B=http://127.0.0.1:8084
PUBLICO=https://radarenem-projetoaplicado3-kirasapiens.replit.app

mostrar() {
  local a linha='$'
  for a in "$@"; do
    if [[ $a =~ ^[A-Za-z0-9_./:=@%+,-]+$ ]]; then linha+=" $a"
    elif [[ $a != *\"* && $a != *\$* && $a != *\`* ]]; then linha+=" \"$a\""
    else linha+=" '${a//\'/\'\\\'\'}'"; fi
  done
  printf '\n%s\n' "$linha"
  "$@" 2>&1
  printf '[saída %s]\n' "$?"
}

# 1. Credenciais e arquivos sensíveis no Git ------------------------------------------------
{
  echo "# Item 3: credenciais, variáveis e arquivos sensíveis no repositório"
  mostrar git rev-parse --short HEAD
  echo
  echo "## Regras do .gitignore para segredos e dados"
  mostrar git check-ignore -v .env .env.producao .streamlit/secrets.toml data/analytics/dist_exata.parquet microdados.csv
  echo
  echo "## Arquivos de dados, chaves ou .env versionados (só os dois arquivos de configuração de laboratório)"
  printf '\n$ git ls-files | grep -iE "\\.(parquet|csv|zip|pem|key)$|secrets|id_rsa|\\.env"\n'
  git ls-files | grep -iE '\.(parquet|csv|zip|pem|key)$|secrets|id_rsa|\.env'
  echo
  echo "## Padrões de credencial em TODO o histórico (187+ commits, todas as branches)"
  for p in 'AKIA[0-9A-Z]{16}' 'ghp_[A-Za-z0-9]{30}' 'github_pat_' 'sk-[A-Za-z0-9]{20}' 'xox[bp]-' \
           'BEGIN [A-Z ]*PRIVATE KEY' 'postgres(ql)?://[^ ]+:[^ ]+@' 'REPLIT_DB_URL|REPL_IDENTITY'; do
    printf '$ git log --all --oneline -E -G "%s" | wc -l  ->  %s\n' "$p" "$(git log --all --oneline -E -G"$p" | wc -l)"
  done
  echo
  echo "## Senhas escritas em comandos ou SQL (busca genérica, sem repetir o valor no código)"
  echo "## Esperado: só a senha propositalmente errada da Aula 9 (senha_errada)"
  PADRAO="(POSTGRES_PASSWORD|PGPASSWORD)=[A-Za-z0-9]|PASSWORD '[A-Za-z0-9]"
  mostrar git log --all --oneline -E -G "$PADRAO"
  mostrar git grep -nIE "$PADRAO"
  echo
  echo "## O app lê só caminhos de arquivos de variáveis de ambiente; nenhuma senha, token ou IP"
  mostrar git grep -nE "os\.environ" -- app
  mostrar git grep -nIiwE "password|passwd|senha|token|secret|api[_-]?key" -- app scripts requirements.txt .streamlit .replit Dockerfile
  echo "(sem resultados acima: nenhuma credencial no código do app)"
  mostrar git grep -nE "\b([0-9]{1,3}\.){3}[0-9]{1,3}\b" -- app .streamlit
  echo "(sem resultados acima: nenhum IP fixo no app)"
} > "$EV/01-credenciais.txt"

# 2. Portas -----------------------------------------------------------------------------------
docker rm -f "$C" >/dev/null 2>&1
docker run -d --name "$C" -p 127.0.0.1:8084:8501 \
  -v "$PWD/data/analytics:/app/data/analytics:ro" radar-enem-app:v3 >/dev/null
for _ in $(seq 40); do curl -s -o /dev/null "$B/_stcore/health" && break; sleep 1; done
{
  echo "# Item 2: portas declaradas e portas realmente abertas"
  mostrar grep -n "EXPOSE" Dockerfile
  mostrar grep -nA2 "^\[\[ports\]\]" .replit
  mostrar grep -nE "server.port|server.address" .replit
  echo
  echo "## Sockets em escuta dentro do contêiner (porta em hexadecimal; 2135 = 8501)"
  printf '\n$ docker exec %s cat /proc/net/tcp /proc/net/tcp6 | awk '"'"'$4 == "0A" {print $2}'"'"'\n' "$C"
  docker exec "$C" sh -c 'cat /proc/net/tcp /proc/net/tcp6 2>/dev/null' | awk '$4 == "0A" {print $2}'
  mostrar docker port "$C"
  echo
  echo "## Usuário do processo e opções do Streamlit que reduzem exposição"
  mostrar docker exec "$C" id
  mostrar grep -nE "^(gatherUsageStats|showErrorDetails|toolbarMode|enableXsrfProtection|enableCORS|maxUploadSize|enableStaticServing)" .streamlit/config.toml
} > "$EV/02-portas.txt"

# 3. Dados não servidos pela web ---------------------------------------------------------------
{
  echo "# Item 1: os artefatos não podem ser baixados pelo servidor web"
  echo "# Contêiner local com os artefatos no mesmo caminho do Replit (app/../data/analytics)."
  echo "# O Streamlit serve só app/static/. Rotas desconhecidas devolvem a página inicial (HTML)."
  printf '\n$ head -c 4 data/analytics/dist_exata.parquet   # assinatura de um arquivo parquet\n'
  head -c 4 data/analytics/dist_exata.parquet; echo
  printf '\n$ curl -s %s/ | md5sum   # página inicial\n' "$B"
  curl -s "$B/" | md5sum
  for p in /app/static/fonts/ibm-plex-sans-400.woff2 \
           /app/static/../../data/analytics/dist_exata.parquet \
           /app/static/%2e%2e/%2e%2e/data/analytics/dist_exata.parquet \
           /app/static/..%2f..%2fdata/analytics/dist_exata.parquet \
           /data/analytics/dist_exata.parquet /app/data/analytics/dist_exata.parquet \
           /media/dist_exata.parquet; do
    printf '\n$ curl -s --path-as-is %s%s\n' "$B" "$p"
    curl -s --path-as-is -o /tmp/aula12-resp.$$ -w 'HTTP %{http_code}, %{content_type}, %{size_download} bytes' "$B$p"
    printf ', início: %s, md5: %s\n' "$(head -c 4 /tmp/aula12-resp.$$ | tr -dc '[:print:]')" "$(md5sum < /tmp/aula12-resp.$$ | cut -c1-32)"
  done
  rm -f /tmp/aula12-resp.$$
  echo
  echo "## Fora da imagem: .dockerignore em lista de permissão"
  mostrar grep -vE "^#|^$" .dockerignore
  mostrar docker exec "$C" sh -c "find / -xdev -name '*.parquet' -not -path '/app/data/*' -not -path '*/site-packages/*' 2>/dev/null | wc -l"
  echo "(0: nenhum parquet do projeto dentro da imagem; os de /app/data vêm do volume somente leitura)"
  mostrar docker exec "$C" sh -c "find / -xdev -name '*.parquet' -path '*/site-packages/*' 2>/dev/null"
  echo "(arquivos de teste e metadados das bibliotecas pyarrow e altair, sem dados do projeto)"
} > "$EV/03-dados-nao-servidos.txt"
docker rm -f "$C" >/dev/null

# 4. Site publicado (só cabeçalhos de duas requisições GET) -----------------------------------
{
  echo "# Site publicado no Replit: transporte e cabeçalhos"
  printf '\n$ curl -sS -o /dev/null -D - http://%s/\n' "${PUBLICO#https://}"
  curl -sS -o /dev/null -D - --max-time 20 "http://${PUBLICO#https://}/" | grep -iE "^HTTP|^location" | tr -d '\r'
  printf '\n$ curl -sS -o /dev/null -D - %s/_stcore/health\n' "$PUBLICO"
  curl -sS -o /dev/null -D - --max-time 20 "$PUBLICO/_stcore/health" | tr -d '\r' | grep -viE "^(date|set-cookie|content-length|cache-control|replit|x-replit|via|etag|vary):?"
} > "$EV/04-site-publicado.txt"

sed -i "s#$HOME#~#g; s/[[:space:]]*\$//" "$EV"/*.txt
echo "Evidências gravadas em $EV/"
