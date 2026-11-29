# Aula 12: Auditoria de segurança de rede e exposição controlada de serviços

Roteiro de Atividade EaD, Aula 12 / EaD 4. Unidade curricular Aplicação de Serviços na Nuvem
(Computação em Nuvem, Prof. Felipe Sovernigo).

| Identificação | |
| --- | --- |
| Projeto Integrador | Radar ENEM |
| Estudantes | Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende |
| Data de entrega | 29/11/2026 |
| Estratégia | Sala de aula invertida / ensaio tecnológico |

## 1. Cenário e relação com o Radar ENEM real

O cenário do roteiro é um ambiente de homologação com três camadas na mesma VPC:

- frontend web nas portas 80 e 443;
- API do motor estatístico na 8080;
- PostgreSQL na 5432 e Redis na 6379.

As três camadas usam um único grupo de segurança, que libera tudo para `0.0.0.0/0`.

O Radar ENEM publicado hoje é mais simples:

- um único processo Streamlit (porta 8501) faz a interface e os cálculos;
- não há banco nem cache: os dados são cinco arquivos agregados (parquet) lidos do disco;
- a publicação é no Replit, que expõe só HTTPS (`docs/av6/nuvem.md`).

As etapas 1 e 2 respondem ao cenário do roteiro e usam o plano de rede da VPC
`10.20.0.0/16` feito no Incremento 4 (Aula 11). A etapa 3 audita o repositório e o app
reais, com evidências de comandos em `evidencias/`, gravadas pelo script `auditar.sh`.

## 2. Etapa 1: auditoria de vulnerabilidades e riscos

| Regra auditada | Vulnerabilidade e risco | Impacto técnico e de negócio | Alocação correta |
| --- | --- | --- | --- |
| **Falha 1 (R-01)**: entrada em todas as portas, de `0.0.0.0/0` | Anula o firewall. Qualquer serviço que escute em qualquer porta de qualquer instância fica acessível pela internet: portas de depuração, painéis administrativos, a própria API 8080 sem passar pelo frontend, serviços esquecidos. As regras R-02 a R-04 ficam redundantes, porque R-01 já libera tudo. Em minutos, o ambiente aparece em varreduras automáticas | Invasão por qualquer serviço vulnerável. A API pode ser chamada direto, sem o frontend, o que permite abuso em massa de um processamento estatístico caro e negação de serviço. Se o ambiente for comprometido, a homologação vira ponto de partida para outros ataques. Para o negócio: indisponibilidade, custo de nuvem e perda de confiança das escolas e estudantes | Só o frontend (balanceador ou proxy) fica na **sub-rede pública** 10.20.1.0/24, com 80 e 443 abertos. A API vai para a **sub-rede privada** 10.20.2.0/24, e o banco e o cache para a **sub-rede privada isolada** 10.20.3.0/24. A R-01 é apagada, sem substituta |
| **Falha 2 (R-02)**: SSH (22) aberto para `0.0.0.0/0` | Expõe o login administrativo à internet inteira. Robôs testam senhas e chaves vazadas o dia todo na porta 22. Uma falha no próprio OpenSSH também fica explorável de qualquer lugar | Força bruta ou chave vazada dá acesso de shell à instância. Daí o invasor lê variáveis de ambiente com as senhas do banco, instala mineradores ou ransomware e altera o motor estatístico, publicando resultados falsos. É o pior cenário de integridade para um produto que informa estudantes | Nenhuma instância com 22 aberto para a internet. Preferência: acesso pelo **Session Manager** (sem porta aberta, sessão registrada). Alternativa: **bastion** na sub-rede pública com 22 aceito só do IP fixo da VPN da equipe (`/32`) e, a partir dele, 22 para a API |
| **Falha 3 (R-03)**: PostgreSQL (5432) aberto para `0.0.0.0/0` | O banco com os microdados tratados fica acessível direto. A justificativa ("scripts locais de ETL") troca a proteção da rede pela senha. A senha não protege contra força bruta, contra falhas na autenticação do PostgreSQL nem contra credenciais que vazem dos computadores dos desenvolvedores | Vazamento ou sequestro de dados: cópia da base inteira, ransomware (apagar e pedir resgate) ou alteração silenciosa dos dados que alimentam as estatísticas. Os microdados do ENEM tratados podem conter atributos sensíveis. Um vazamento exige notificação pela LGPD e expõe a instituição a sanções | Banco na **sub-rede privada isolada** (10.20.3.0/24), sem IP público e sem rota `0.0.0.0/0`, aceitando 5432 só da API. O ETL roda **dentro da VPC**, como job na sub-rede privada, ou o desenvolvedor usa um túnel temporário pelo Session Manager. Nunca porta aberta |
| **Falha 4 (R-04 e grupo único)**: Redis (6379) aberto para `0.0.0.0/0`, e o mesmo grupo de segurança em todas as camadas | O Redis é feito para redes confiáveis: por padrão, não tem senha nem TLS. Exposto, aceita comandos de qualquer pessoa. É um vetor conhecido de invasão: gravar arquivos no servidor pelo `CONFIG SET` e executar código por módulos. Com um grupo único, não há como separar camadas: o que vale para o frontend vale para o banco, e uma instância comprometida alcança todas as outras em todas as portas | Leitura e envenenamento do cache: respostas estatísticas erradas servidas aos usuários e possível vazamento de consultas recentes. O comando `FLUSHALL` derruba o desempenho, e o servidor pode ser tomado. Para o negócio: resultados não confiáveis e indisponibilidade. Sem segmentação, um único ponto fraco compromete tudo | Cache na **sub-rede privada isolada**, junto com o banco, aceitando 6379 só da API, com AUTH e TLS ativados. O grupo único dá lugar a **três grupos** (`SG-Frontend`, `SG-Backend-API`, `SG-Dados`) que se referenciam entre si (etapa 2) |

**Observação sobre a R-05 (saída irrestrita).** Ela não está entre as quatro falhas pedidas,
mas agrava todas. Uma instância invadida consegue enviar os dados para qualquer servidor e
receber comandos de fora. A refatoração limita a saída ao necessário (etapa 2).

## 3. Etapa 2: refatoração dos grupos de segurança

Os grupos de segurança guardam o estado das conexões (questão 2): a resposta de uma conexão
permitida volta sem regra extra. Por isso as regras abaixo descrevem só quem pode **iniciar**
cada conexão. Usar o grupo como origem (encadeamento), em vez de um bloco de IPs, faz a
regra acompanhar as instâncias quando elas mudam de IP ou de quantidade.

| Grupo | Direção | Protocolo | Porta(s) | Origem / destino autorizado | Justificativa (exposição mínima) |
| --- | --- | --- | --- | --- | --- |
| `SG-Frontend` | Entrada | TCP | 80, 443 | `0.0.0.0/0` (e `::/0`) | É o único serviço que precisa ser público: os estudantes acessam de qualquer rede. A 443 recebe o HTTPS, e a certificação termina aqui. A 80 existe só para redirecionar para a 443 (o Replit já faz isso: `301` para `https://`, evidência 04) |
| `SG-Backend-API` | Entrada | TCP | 8080 | `SG-Frontend` | Só o frontend chama a API. Os filtros que o usuário digita (nota, faixa de renda) entram pelo HTTPS e são repassados pelo frontend, nunca direto da internet. No Radar real, a porta é 8501 |
| `SG-Backend-API` | Entrada | TCP | 22 | `SG-Bastion`. Se a equipe usar o Session Manager, **nenhuma regra** | Administração só a partir do bastion, que por sua vez só aceita o IP da VPN da equipe. Com o Session Manager, a porta 22 deixa de existir na rede, e cada sessão fica registrada |
| `SG-Dados` | Entrada | TCP | 5432 | `SG-Backend-API` (e `SG-ETL`, se o ETL for um serviço separado) | Só a aplicação lê o banco. O ETL local da R-03 passa a rodar na VPC. O banco fica sem IP público na sub-rede isolada |
| `SG-Dados` | Entrada | TCP | 6379 | `SG-Backend-API` | O cache só é usado pela API. Junto com AUTH e TLS no Redis, fecha o vetor da R-04 |
| `SG-Frontend` | Saída | TCP | 8080 | `SG-Backend-API` | O frontend só precisa falar com a API. Se for invadido, não consegue alcançar o banco nem a internet |
| `SG-Backend-API` | Saída | TCP | 5432, 6379 | `SG-Dados` | Conexões de dados só para a camada de dados |
| `SG-Backend-API` | Saída | TCP | 443 | `0.0.0.0/0`, pela rota da sub-rede para o NAT Gateway; S3 pelo endpoint de gateway | Atualizações de pacotes e download dos microdados do INEP. Só HTTPS iniciado de dentro: o NAT não aceita conexões vindas de fora. Substitui a R-05 |
| `SG-Dados` | Saída | nenhuma | nenhuma | nenhuma | O banco e o cache não iniciam conexões. As respostas às consultas voltam pelo controle de estado |
| `SG-Bastion` (opcional) | Entrada | TCP | 22 | IP fixo da VPN da equipe (`/32`) | Só se não houver Session Manager. A origem é um endereço, não a internet |
| `SG-Bastion` (opcional) | Saída | TCP | 22 | `SG-Backend-API` | O bastion só serve para chegar às instâncias da aplicação |

![Cadeia de grupos de segurança](diagrama-grupos.png)

Como segunda camada, as listas de controle de acesso das sub-redes (NACL), que não guardam
estado, podem negar à sub-rede de dados qualquer tráfego que não venha de 10.20.2.0/24. Assim,
um erro num grupo de segurança não basta para expor o banco.

## 4. Etapa 3: checklist aplicado ao Radar ENEM

Auditoria feita em 29/11/2026, no commit `635a01a` da branch `atividades-computacao-em-nuvem`,
no site publicado e num contêiner local da imagem do app (`radar-enem-app:v3`).

| Item | Status | Evidência técnica ou plano de correção |
| --- | --- | --- |
| **1. Isolamento dos dados** | **Conforme** | Não há banco. Os dados são cinco arquivos agregados, já filtrados pelo piso de grupo (`docs/privacidade.md`, R3). Eles ficam fora do alcance público em quatro camadas: **(a)** fora do Git: `/data/*` e `*.parquet` no `.gitignore`, e `git ls-files` não lista nenhum parquet, csv ou zip (evidência 01); **(b)** fora da imagem: o `.dockerignore` é uma lista de permissão, e não há nenhum parquet do projeto dentro da imagem (evidência 03); **(c)** fora do servidor web: o Streamlit serve só `app/static/` (fontes). Tentativas de path traversal até `data/analytics/dist_exata.parquet` deram `HTTP 400`, e as rotas diretas devolveram a página inicial (HTML com o mesmo md5 da raiz), nunca o arquivo, que começa com `PAR1` (evidência 03); **(d)** no Replit, o projeto é privado e só a publicação é pública (`docs/deploy/replit.md`, checklist marcado). O app lê os arquivos do disco local pelos caminhos de `RADAR_DIST_*`, sem rede. Nos laboratórios, eles entram por volume somente leitura (Aulas 7 e 8) |
| **2. Portas expostas** | **Conforme** | Uma única porta declarada: `EXPOSE 8501` no `Dockerfile` e `localPort = 8501` → `externalPort = 80` no `.replit`. O Replit publica só HTTPS (443), redireciona HTTP com `301` e envia HSTS (`max-age=63072000`, evidência 04). Dentro do contêiner, o único socket em escuta é o 8501 (`/proc/net/tcp`: `00000000:2135`), sem porta de depuração. O processo roda como o usuário `radar` (uid 1000), não root. Opções do Streamlit que reduzem a exposição: `showErrorDetails = "type"` (o erro não mostra valores digitados), `toolbarMode = "viewer"`, `enableXsrfProtection` e `enableCORS` ligados, `maxUploadSize = 1` e `gatherUsageStats = false` (evidência 02) |
| **3. Credenciais e variáveis** | **Conforme, com ressalva** | O app não tem senha, token nem chave: nenhuma ocorrência no código e nenhum IP fixo em `app/` ou `.streamlit/`. A configuração vem de variáveis de ambiente (`RADAR_DIST_*` e `RADAR_VERSAO`). O `.gitignore` cobre `.env`, `.env.*` e `.streamlit/secrets.toml` (verificado com `git check-ignore`). Busca em **todo o histórico** (187 commits, todas as branches): zero ocorrências de chaves AWS, tokens do GitHub, chaves privadas, URLs de banco com senha e variáveis do Replit (evidência 01). **Ressalva:** o material dos laboratórios das Aulas 9 e 11 tem as senhas `radar_lab_123` e `enem_secret_2026`. Elas vêm dos roteiros da disciplina e protegem bancos locais, temporários, sem dados reais e publicados só em `127.0.0.1` ou em rede interna; não dão acesso a nada. Na Aula 11, a senha já ficou fora do arquivo de configuração (`.env` ignorado; o repositório tem só `exemplo.env`). **Plano:** nos próximos laboratórios, gerar a senha na hora (`openssl rand -base64 24` gravado no `.env`) e nunca reutilizar essas senhas. Apagá-las do histórico não é necessário, por não protegerem nada real |

**Achados adicionais** (não são pendências do checklist):

- **Cabeçalhos de segurança.** O site publicado não envia `Content-Security-Policy` nem
  `X-Frame-Options` (evidência 04). Em tese, a página pode ser exibida dentro de outro site
  (clickjacking). O risco é baixo: o app não tem login nem ações com efeito, e nada do usuário
  é gravado (R6). O Replit não permite definir cabeçalhos sem um proxy na frente. Fica
  registrado para uma eventual migração para a VPC da Aula 11, onde o balanceador ou o Nginx
  acrescentaria esses cabeçalhos.
- **O servidor atende em `0.0.0.0:8501`.** É necessário para o proxy da plataforma alcançar o
  processo. A porta 8501 em si não é publicada: no Replit só passa a 80/443, e nos
  laboratórios o mapeamento usa `127.0.0.1`.
- **Conferido na Aula 11.** Na rede Docker, o hospedeiro ainda alcança um banco em rede
  interna sem porta publicada. O isolamento por rede não substitui o controle de quem acessa
  o servidor. É mais um motivo para os grupos de segurança da etapa 2 usarem o grupo de
  origem, e não só sub-redes.

## 5. Questionário

| Questão | Resposta | Justificativa |
| --- | --- | --- |
| 1. Regra de entrada do banco na 5432 | **(B)** Permitir só a partir do `SG-Backend-API` ou da sub-rede privada da aplicação | A senha não substitui o isolamento (A). O usuário nunca fala com o banco (C). Desligar o firewall não muda a latência de forma relevante e remove a proteção (D) |
| 2. Grupos de segurança stateful | **(A)** A resposta de uma conexão de entrada permitida sai automaticamente, sem regra de saída | O grupo guarda o estado da conexão. A (D) descreve o comportamento sem estado, típico das NACLs, que exigem abrir as portas efêmeras de retorno. A (B) é falsa: o grupo nega tudo por padrão |
| 3. SSH 22 aberto para `0.0.0.0/0` | **(B)** Força bruta automatizada vinda de qualquer IP. Correção: restringir a origem ao IP da VPN ou usar bastion ou gerenciador de sessão sem porta pública | A criptografia do SSH protege a conversa, não impede alguém de tentar senhas (D). Mudar a porta ou o protocolo não resolve (A, C) |

## 6. Conclusão

O grupo de segurança do cenário falha justamente no que deveria fazer, que é separar:

- a R-01 abre todas as portas;
- as R-02 a R-04 expõem à internet a administração, o banco e o cache;
- o grupo único impede qualquer segmentação.

A refatoração deixa só o frontend público, nas portas 80 e 443. Cada camada seguinte aceita
conexões apenas do grupo anterior. Banco e cache ficam numa sub-rede sem rota externa. A
administração passa a usar sessão gerenciada, e a saída da aplicação se limita a HTTPS pelo
NAT.

No Radar ENEM real, a auditoria não encontrou credenciais no código nem no histórico. Há uma
única porta, servida por HTTPS, e os dados não podem ser baixados pelo servidor web. Ficam
dois registros: as senhas de laboratório das Aulas 9 e 11, sem uso real, e a falta de
cabeçalhos de segurança, um risco baixo que só tem correção fora do Replit.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `auditar.sh` | Executa a auditoria da etapa 3 e grava as evidências |
| `evidencias/01-credenciais.txt` | `.gitignore`, arquivos versionados, busca de segredos no histórico, variáveis do app |
| `evidencias/02-portas.txt` | `EXPOSE`, `.replit`, sockets em escuta, usuário do processo, opções do Streamlit |
| `evidencias/03-dados-nao-servidos.txt` | Tentativas de baixar os artefatos pelo servidor web e conteúdo da imagem |
| `evidencias/04-site-publicado.txt` | Redirecionamento para HTTPS e cabeçalhos do site publicado |
| `diagrama-grupos.png` | Cadeia de grupos de segurança da etapa 2 |
