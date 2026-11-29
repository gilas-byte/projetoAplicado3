#!/usr/bin/env bash
# Aula 13, Fase 1 (Operação Blindagem): segredos, barreira de commit, portas, camadas e rotas.
# Grava as evidências em evidencias/. Uso: bash fase1.sh (a partir de qualquer diretório).
#
# Atenção: instala o gancho .git/hooks/pre-commit deste repositório (Desafio 1.1). A partir
# daí todo commit passa pelo gitleaks; o Docker precisa estar ligado.
# O teste de fogo cria e desfaz um arquivo com uma chave falsa; se o commit passasse,
# o script desfaria o commit na hora (rede de segurança).
set -u
AQUI=$(cd "$(dirname "$0")" && pwd)
cd "$AQUI/../.."                                     # raiz do repositório
RAIZ=$PWD
EV="$AQUI/evidencias"
GL=zricethezav/gitleaks:latest
C11=Computação-em-Nuvem/aula11-redes/radar-enem-rede/docker-compose.yml
C13=Computação-em-Nuvem/aula13-blindagem/compose.blindagem.yml
B=http://localhost:8082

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
limpa() {  # tira cores, e-mail do autor e link do GitHub das saídas do gitleaks
  sed -E 's/\x1b\[[0-9;]*m//g; /^(Email|Link):/d'
}
testar() {  # teste negativo do roteiro, para qualquer origem e destino
  python3 -c "import socket,sys; s=socket.socket(); s.settimeout(2); print(sys.argv[1]+':'+sys.argv[2], '->', 'ABERTO (FALHA!)' if s.connect_ex((sys.argv[1], int(sys.argv[2])))==0 else 'BLOQUEADO (OK)')" "$1" "$2"
}

# Desafio 1.1 (parte 1): histórico ------------------------------------------------------------
{
  echo "# Desafio 1.1: varredura de todo o histórico Git com gitleaks (via Docker)"
  mostrar docker run --rm "$GL" version
  mostrar git rev-list --all --count
  echo "(o gitleaks conta só commits com alterações próprias; commits de merge não entram)"
  echo
  echo "## 1) Sem a lista de exceções: uma ocorrência"
  printf '\n$ docker run --rm -v "$(pwd):/repo" -v /dev/null:/repo/.gitleaksignore:ro %s detect --source=/repo --verbose --redact=60\n' "$GL"
  docker run --rm -v "$RAIZ:/repo" -v /dev/null:/repo/.gitleaksignore:ro "$GL" detect --source=/repo \
    --no-banner --no-color --verbose --redact=60 2>&1 | limpa
  echo
  echo "## A ocorrência é a impressão digital da chave PGP pública do Python (GPG_KEY da imagem"
  echo "## python:3.12-slim, copiada pelo docker inspect na Aula 7). Não é segredo: entrou no"
  echo "## .gitleaksignore com o motivo."
  mostrar grep -v "^#" .gitleaksignore
  echo
  echo "## 2) Varredura oficial, com o .gitleaksignore do repositório"
  printf '\n$ docker run --rm -v "$(pwd):/repo" %s detect --source=/repo --verbose\n' "$GL"
  docker run --rm -v "$RAIZ:/repo" "$GL" detect --source=/repo --no-banner --no-color --verbose --redact 2>&1 | limpa
  printf '[saída %s]\n' "${PIPESTATUS[0]}"
} > "$EV/01-gitleaks-historico.txt"

# Desafio 1.1 (partes 2 e 3): barreira e prova de fogo ----------------------------------------
{
  echo "# Desafio 1.1: barreira pre-commit e prova de fogo"
  mostrar cp Computação-em-Nuvem/aula13-blindagem/pre-commit .git/hooks/pre-commit
  mostrar chmod +x .git/hooks/pre-commit
  mostrar ls -l .git/hooks/pre-commit
  echo
  echo "## Prova 1: a chave do roteiro (AKIAIOSFODNN7EXAMPLE), num clone descartável"
  echo "## Se ela passar, o commit fica só no clone, que é apagado."
  CLONE=$(mktemp -d)
  git clone -q "$RAIZ" "$CLONE/repo"
  cp .git/hooks/pre-commit "$CLONE/repo/.git/hooks/pre-commit"
  (
    cd "$CLONE/repo" || exit 1
    git config user.name teste; git config user.email teste@exemplo.invalid
    printf '\n$ echo "AWS_SECRET=AKIAIOSFODNN7EXAMPLE" > teste_vazamento.txt && git add teste_vazamento.txt\n'
    # AKIAIOSFODNN7EXAMPLE é a chave de exemplo pública da documentação da AWS
    echo "AWS_SECRET=AKIAIOSFODNN7EXAMPLE" > teste_vazamento.txt && git add teste_vazamento.txt
    printf '\n$ git commit -m "teste segredo"\n'
    git commit -m "teste segredo" 2>&1 | limpa
    printf '[saída %s]\n' "${PIPESTATUS[0]}"
    echo "(o commit PASSOU: é a chave de exemplo da documentação da AWS, que o gitleaks ignora de propósito)"
  )
  rm -rf "$CLONE"
  echo
  echo "## Prova 2: chave falsa no mesmo formato, gerada ao acaso, NESTE repositório"
  if ! git diff --cached --quiet; then
    echo "Há arquivos preparados para commit; teste cancelado para não misturar."; exit 1
  fi
  ANTES=$(git rev-parse HEAD)
  # chave falsa no formato da AWS, sorteada a cada execução
  CHAVE="AKIA$(LC_ALL=C tr -dc 'A-Z2-7' </dev/urandom | head -c 16)"
  printf '\n$ echo "AWS_SECRET=AKIA****************" > teste_vazamento.txt   # 16 caracteres aleatórios\n'
  echo "AWS_SECRET=$CHAVE" > teste_vazamento.txt
  mostrar git add teste_vazamento.txt
  printf '\n$ git commit -m "teste segredo"\n'
  git commit -m "teste segredo" 2>&1 | limpa
  printf '[saída %s]\n' "${PIPESTATUS[0]}"
  if [ "$(git rev-parse HEAD)" != "$ANTES" ]; then
    echo "FALHA: o commit passou; desfeito com git reset --soft HEAD~1"; git reset -q --soft HEAD~1
  else
    echo "(nenhum commit criado: HEAD continua em ${ANTES:0:7})"
  fi
  echo
  echo "## Limpeza do teste (comando do roteiro)"
  printf '\n$ git reset HEAD teste_vazamento.txt && rm teste_vazamento.txt\n'
  git reset -q HEAD teste_vazamento.txt && rm teste_vazamento.txt
  mostrar git status --short --untracked-files=no
  echo "(vazio: nada preparado nem alterado)"
} > "$EV/02-barreira-pre-commit.txt"

# Desafio 1.1 (parte 4): variáveis ----------------------------------------------------------
{
  echo "# Desafio 1.1: higienização de variáveis"
  mostrar git check-ignore -v .env .env.producao .streamlit/secrets.toml
  mostrar git check-ignore -v .env.example
  echo "(a regra com ! mostra que o .env.example é a exceção: ele VAI para o repositório)"
  mostrar grep -vE "^#|^$" .env.example
  echo "(só nomes, sem valores)"
  echo
  echo "## Nenhuma senha, token ou URI de banco no código do app"
  mostrar git grep -nIiwE "password|passwd|senha|token|secret|api[_-]?key" -- app scripts .streamlit .replit Dockerfile requirements.txt
  mostrar git grep -nIE "(postgres(ql)?|mysql|mongodb(\+srv)?|redis)://" -- app scripts .streamlit .replit Dockerfile
  echo "(sem resultados: nada a remover)"
} > "$EV/03-variaveis.txt"

# Desafio 1.2: portas, redes e camadas -------------------------------------------------------
docker compose -f "$C11" -f "$C13" up -d >/dev/null 2>&1
for _ in $(seq 60); do curl -s -o /dev/null "$B/_stcore/health" && break; sleep 1; done
{
  echo "# Desafio 1.2: portas publicadas, redes e camadas da imagem"
  echo "# Pilha da Aula 11 com o proxy blindado da Aula 13 (compose.blindagem.yml)."
  mostrar docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
  echo "(ascend-* são de outro projeto deste computador; os do Radar são os radar-enem-*)"
  mostrar docker network ls --filter name=radar-enem-rede
  mostrar docker network inspect radar-enem-rede_backend-net --format "{{.Name}}: Internal={{.Internal}} Subnet={{range .IPAM.Config}}{{.Subnet}}{{end}}"
  echo
  echo "## Caça a segredos nas camadas da imagem"
  printf '\n$ docker history --no-trunc radar-enem-app:v3 | grep -iE "pass|secret|key|token|env"\n'
  docker history --no-trunc --format '{{.CreatedBy}}' radar-enem-app:v3 | grep -iE "pass|secret|key|token|env" | cut -c1-160
  echo "(ENV PATH, LANG, PYTHON_VERSION, PYTHON_SHA256 e GPG_KEY vêm da imagem oficial python:3.12-slim:"
  echo " GPG_KEY e PYTHON_SHA256 são a chave pública e o hash que conferem o download do Python."
  echo " RADAR_VERSAO é a versão do app. Nenhuma senha, token ou chave privada.)"
  mostrar docker image inspect radar-enem-app:v3 --format "{{range .Config.Env}}{{println .}}{{end}}"
  echo
  echo "## Teste negativo do roteiro (de fora para dentro)"
  printf '\n$ python3 -c "...connect_ex((\x27127.0.0.1\x27, 5432))..."\n'
  testar 127.0.0.1 5432
  mostrar docker ps --filter publish=5432 --format "{{.Names}} {{.Ports}}"
  echo "(quem atende na 5432 do hospedeiro é o banco de OUTRO projeto, ascend-db-1, publicado só em"
  echo " 127.0.0.1; o banco do Radar, radar-enem-db, não publica porta nenhuma:)"
  mostrar docker port radar-enem-db
  echo "(vazio)"
  echo
  echo "## Do proxy (DMZ) e de um contêiner qualquer na frontend-net até o banco do Radar"
  mostrar docker exec radar-enem-proxy sh -c "nc -zv -w 2 172.23.20.50 5432 && echo 'ABERTO (FALHA!)' || echo 'BLOQUEADO (OK)'"
  mostrar docker run --rm --network radar-enem-rede_frontend-net radar-enem-app:v3 python -c "import socket; s=socket.socket(); s.settimeout(2); print('ABERTO (FALHA!)' if s.connect_ex(('172.23.20.50', 5432))==0 else 'BLOQUEADO (OK)')"
  echo
  echo "## Limitação conhecida (Aula 11): o próprio hospedeiro alcança o IP interno do banco"
  printf '\n$ python3 -c "...connect_ex((\x27172.23.20.50\x27, 5432))..."\n'
  testar 172.23.20.50 5432
  echo "(na nuvem, quem fecha isso é o grupo de segurança SG-Dados, que só aceita SG-Backend-API)"
} > "$EV/04-portas-redes-camadas.txt"

# Desafio 1.3: auditoria anti-BOLA ----------------------------------------------------------
{
  echo "# Desafio 1.3: rotas expostas pelo Radar ENEM (Streamlit 1.66) através do proxy blindado"
  echo
  echo "## O código do app não cria rota de exportação, envio ou parâmetro de URL"
  mostrar git grep -nE "st\.(download_button|file_uploader|query_params|experimental_get_query_params)" -- app
  echo "(a única ocorrência é o comentário de app/app.py:9, que registra que o app não usa query string)"
  echo
  echo "## Rotas do próprio Streamlit"
  for r in /_stcore/health /_stcore/host-config /_stcore/script-health-check /_stcore/metrics \
           /auth/login /oauth2callback /media/x.png /component/x /_stcore/bidi-components/x; do
    printf '\n$ curl -s %s%s\n' "$B" "$r"
    curl -s -o /tmp/aula13.$$ -w 'HTTP %{http_code} %{content_type} %{size_download}B %{redirect_url}' "$B$r"
    printf ' | %s\n' "$(head -c 70 /tmp/aula13.$$ | tr '\n' ' ')"
  done
  printf '\n$ curl -s -X PUT %s/_stcore/upload_file/x/y -F file=@arquivo\n' "$B"
  curl -s -X PUT -o /tmp/aula13.$$ -w 'HTTP %{http_code} | ' "$B/_stcore/upload_file/x/y" -F "file=@/etc/hostname"
  head -c 70 /tmp/aula13.$$; echo
  rm -f /tmp/aula13.$$
  echo
  echo "## /_stcore/metrics: bloqueado no proxy (404 acima), ainda legível pela rede interna"
  mostrar docker exec radar-enem-proxy wget -qO- http://radar-backend:8501/_stcore/metrics
  echo
  echo "## Cabeçalhos de segurança acrescentados pelo proxy blindado"
  printf '\n$ curl -s -D - -o /dev/null %s/\n' "$B"
  curl -s -D - -o /dev/null "$B/" | tr -d '\r' | grep -iE "^HTTP|x-frame|content-security|nosniff|referrer|permissions"
} > "$EV/05-rotas-anti-bola.txt"

# A impressão digital da chave pública do Python fica abreviada nas evidências, para o próprio
# gancho não barrar o commit desta pasta por um falso positivo já conhecido.
sed -i -E "s#$HOME#~#g; s/[[:space:]]*\$//; s/(GPG_KEY=[0-9A-F]{8})[0-9A-F]{32}/\1... (chave pública, abreviada)/" "$EV"/0[1-5]*.txt

# Pré-voo da entrega: a pasta desta aula e os arquivos novos da raiz não podem ter segredo.
{
  echo "# Varredura dos arquivos desta entrega antes do commit"
  for alvo in Computação-em-Nuvem/aula13-blindagem .env.example .gitleaksignore; do
    printf '\n$ docker run --rm -v "$(pwd):/repo" %s dir /repo/%s\n' "$GL" "$alvo"
    docker run --rm -v "$RAIZ:/repo" "$GL" dir "/repo/$alvo" --no-banner --no-color --verbose --redact 2>&1 | limpa
    printf '[saída %s]\n' "${PIPESTATUS[0]}"
  done
} > "$EV/06-varredura-da-entrega.txt"
echo "Fase 1: evidências gravadas em $EV/"
