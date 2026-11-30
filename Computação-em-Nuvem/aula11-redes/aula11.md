# Aula 11: Redes e contêineres com Docker, e Incremento 4 (Radar ENEM)

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo).

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

Laboratório local em 29/11/2026: Docker 29.1.3, Docker Compose 2.29.7, imagens `nginx:alpine`
e `postgres:15-alpine`. No lugar do backend de exemplo do roteiro, que era um Nginx com um
JSON fixo, usamos o Radar ENEM real do Projeto Aplicado: a imagem `radar-enem-app:v3`, com
os artefatos agregados num volume somente leitura.

Todos os passos estão no script `coletar.sh`, que grava as saídas completas em
`evidencias/`. As capturas de terminal deste relatório foram geradas a partir dessas saídas,
sem edição do conteúdo. As capturas do navegador são reais e foram feitas por um navegador
automatizado. Em duas saídas, o domínio de busca do computador, que identifica a rede
privada dele, aparece como `<domínio-de-busca-do-hospedeiro>`.

## 1. Objetivo

O objetivo foi montar a rede do Radar ENEM em três camadas:

- um proxy Nginx, único ponto de entrada;
- o aplicativo como ponte entre duas redes;
- o PostgreSQL numa rede interna, sem saída e sem porta publicada.

Depois, verificamos o isolamento, investigamos DNS, rotas, falhas e acesso administrativo,
e levamos o desenho para uma VPC na nuvem (Incremento 4).

## 2. Diferenças em relação ao roteiro

| Roteiro | Executado | Motivo |
| --- | --- | --- |
| Backend `nginx:alpine` com JSON fixo | `radar-enem-app:v3` (Streamlit, porta 8501), 1,5 GiB de memória, `radar.env` da Aula 7 e artefatos em `/dados` somente leitura | Usar o aplicativo real do projeto |
| `nginx.conf` sem cabeçalhos de WebSocket | Acrescentados `Upgrade`, `Connection`, HTTP/1.1 e `Host $http_host` | Sem eles o Streamlit não funciona. O teste está na seção 5 |
| Projeto Compose `radar-enem-network` | `name: radar-enem-rede` | Esse nome já é o de uma execução anterior deste laboratório, de 05/11. Repetido, o Compose trataria aqueles contêineres como seus |
| Sub-redes 172.20.10.0/24 e 172.20.20.0/24 | 172.23.10.0/24 e 172.23.20.0/24, com os mesmos finais de IP (.10, .20, .50) | As faixas do roteiro estão ocupadas pelas redes de 05/11, e o Docker recusa faixas sobrepostas (`Pool overlaps`, seção 3) |
| Contêineres `radar-proxy`, `radar-backend` e `radar-db` | Serviços com esses nomes (o DNS responde por eles), contêineres `radar-enem-proxy`, `radar-enem-backend` e `radar-enem-db` | Os nomes do roteiro pertencem aos contêineres de 05/11 |
| `ports: "8080:80"` | `"127.0.0.1:8082:80"` | As portas 8080 e 8081 são de outros projetos. Publicar só em 127.0.0.1 impede o acesso de outras máquinas da rede |
| Senha no `docker-compose.yml` | Senha no `.env`, fora do Git. O repositório leva só `exemplo.env` | O repositório é público |
| `docker exec -it` e `docker run -it` | Sem `-it` | O terminal usado não é interativo |
| `version: '3.8'` | Removida | O Compose v2 ignora essa chave |

A pasta, os contêineres e as redes de 05/11 não foram alterados.

## 3. Configuração (passos 1 a 3)

**Passo 1.** As sub-redes do roteiro foram recusadas porque já existem neste computador:

```
$ docker network create --driver bridge --subnet 172.20.10.0/24 frontend-net
Error response from daemon: invalid pool request: Pool overlaps with other one on this address space
```

Com as faixas adaptadas, as redes foram criadas, inspecionadas e removidas. A rede interna
saiu com `Internal=true`, sub-rede `172.23.20.0/24` e gateway `172.23.20.1`
(`evidencias/01-passo1-redes-manuais.txt`).

**Passos 2 e 3.** Os arquivos estão em `radar-enem-rede/`: `docker-compose.yml`,
`nginx.conf` e `exemplo.env`. O proxy só sobe depois que o health check do Radar ENEM
fica `healthy` (`depends_on` com `condition: service_healthy`):

```
NAMES                IMAGE                STATUS                   PORTS
radar-enem-proxy     nginx:alpine         Up Less than a second    127.0.0.1:8082->80/tcp
radar-enem-backend   radar-enem-app:v3    Up 6 seconds (healthy)   8501/tcp
radar-enem-db        postgres:15-alpine   Up 6 seconds             5432/tcp
```

Só o proxy tem porta publicada no hospedeiro.

## 4. Captura de tela 1: inspeção da rede interna

![Captura 1](captura-1-inspect.png)

As linhas destacadas mostram:

- o bloco `172.23.20.0/24`;
- `"Internal": true`;
- o backend em `172.23.20.20` e o banco em `172.23.20.50`.

O proxy não aparece: ele não está nesta rede.

## 5. Captura de tela 2: testes de isolamento (passo 5)

![Captura 2](captura-2-isolamento.png)

| Teste | Resultado |
| --- | --- |
| 1. Usuário → proxy | `HTTP/1.1 200 OK` com `X-Proxy-Layer: frontend-net-dmz`. O navegador abriu o WebSocket, e o app desenhou a página com "Versão do app: v3" no rodapé |
| 2. Proxy → banco | Pelo nome: `bad address 'radar-db'`. Pelo IP: ping com 100% de perda e `nc` na porta 5432 com `Operation timed out` |
| 3. Backend → banco | `radar-db` resolvido para `172.23.20.50` e conexão TCP na 5432 aberta. A imagem do Radar não tem `ping` nem `nc`, então o teste usou `getent` e Python |
| Extra: banco → internet | `ping 8.8.8.8`: `Network unreachable`. A rede interna não tem rota de saída |
| Extra: hospedeiro → banco | O `docker port` do banco está vazio, mas o próprio hospedeiro conectou em `172.23.20.50:5432` |

O Radar ENEM aberto pelo proxy, numa captura real do navegador:

![Radar ENEM pelo proxy](captura-app-pelo-proxy.png)

**Achado 1: o `nginx.conf` do roteiro não serve para o Streamlit.** Subimos um segundo
proxy com o arquivo do roteiro, trocando apenas a porta para 8501
(`evidencias/09-proxy-do-roteiro.txt`). O health check respondeu `HTTP 200`, mas a página
não carregou: o navegador tentou abrir o WebSocket 13 vezes em 30 s, e o Nginx respondeu
todas como HTTP comum (`GET /_stcore/stream ... 200`), sem passar para WebSocket
(`101 Switching Protocols`). O Streamlit envia o conteúdo da página por esse canal. Por
isso a tela ficou só com o esqueleto de carregamento:

![Proxy com o nginx.conf do roteiro](captura-proxy-do-roteiro.png)

A correção são quatro linhas no `nginx.conf`:

- `proxy_http_version 1.1`;
- os cabeçalhos `Upgrade` e `Connection`, que o Nginx não repassa por padrão;
- `proxy_read_timeout 1h`, para a conexão longa não cair.

Trocamos também `$host` por `$http_host`, que mantém a porta original no cabeçalho
`Host`. Esse ajuste é preventivo: com a configuração do roteiro, a falha observada foi só
a do WebSocket.

**Achado 2: "não publicar a porta" não isola o banco do próprio hospedeiro.** O Docker
liga cada rede, mesmo a interna, a uma ponte no hospedeiro, com o endereço `172.23.20.1`.
Quem tem acesso ao hospedeiro chega ao banco sem passar pelo proxy. O `internal: true`
isola o banco dos outros contêineres e da internet, mas não do servidor que roda o Docker.
Na nuvem, a proteção equivalente fica no grupo de segurança do banco, que aceita conexões
só da aplicação (seção 8).

## 6. Captura de tela 3: desafios práticos

### Desafio 1: DNS interno

![Captura 3a](captura-3a-dns.png)

O proxy usa o servidor DNS embutido do Docker, `nameserver 127.0.0.11`. Esse servidor só
responde com os nomes dos contêineres que estão numa rede em comum com quem pergunta.
Resultados:

- `radar-backend.` resolveu para `172.23.10.20`, porque proxy e backend dividem a
  `frontend-net`;
- `radar-db.` deu `SERVFAIL`. O Docker não conhece o banco na rede do proxy e passou a
  pergunta ao DNS do hospedeiro, que também não o conhece;
- o backend, que está nas duas redes, resolve `radar-db` (`172.23.20.50`) e `radar-proxy`
  (`172.23.10.10`);
- o banco não resolve `radar-proxy`.

Os comandos do roteiro, sem ponto final, falharam até para `radar-backend`. O `nslookup` do
BusyBox acrescenta ao nome o domínio de busca do hospedeiro, copiado no `resolv.conf`, e
pergunta só por esse nome composto, que não existe. Com o nome absoluto (`radar-backend.`)
ou com `getent`, que segue as regras do sistema, a resolução funciona.

### Desafio 2: interfaces e rotas do backend

![Captura 3b](captura-3b-rotas.png)

A imagem do Radar ENEM não tem o comando `ip`. Usamos um contêiner `nginx:alpine`
descartável dentro do mesmo namespace de rede do backend (`--network container:...`). Ele
vê exatamente as interfaces e rotas do backend sem instalar nada na imagem do app. Também
conferimos a tabela pelo próprio backend, em `/proc/net/route`.

| Interface | Endereço | Rede |
| --- | --- | --- |
| `eth0` | 172.23.20.20/24 | backend-net (interna) |
| `eth1` | 172.23.10.20/24 | frontend-net |

**Qual interface tem a rota padrão e por quê?** A `eth1`: `default via 172.23.10.1 dev
eth1`. A rota padrão sai pela rede que não é interna, porque o Docker não dá rota de saída
a redes com `internal: true`. A `backend-net` tem gateway no IPAM (`172.23.20.1`), mas não
oferece rota padrão. Assim, o backend fala com o banco pela rota direta da `172.23.20.0/24`
e com todo o resto pela `frontend-net`.

A numeração das interfaces não indica a rede. Nesta execução, `eth0` é a rede interna. Num
teste anterior, com outra ordem de conexão, `eth0` era a `frontend-net`. O que vale é a rede
e a rota, não o nome `ethN`.

### Desafio 3: queda de rota e 502

![Captura 3c](captura-3c-502.png)

Com a interface pública do backend desconectada, o proxy respondeu `502 Bad Gateway`. O
log de erro registrou `connect() failed (113: Host is unreachable) ... upstream:
"http://172.23.10.20:8501/"`. A rejeição levou 3,1 s.

O comando do roteiro (`docker network connect --ip 172.23.10.20`) restaurou o acesso
(`HTTP 200`) sem reiniciar nada: o contêiner continuou `running`, com 0 reinícios.

**Achado 3: a reconexão não devolve o nome do serviço.** O Compose registra o nome do
serviço (`radar-backend`) como apelido de DNS ao criar o contêiner. O `docker network
connect` não recoloca esse apelido. Depois da reconexão, o proxy continuou funcionando
porque guardava o IP na memória. Porém, `getent hosts radar-backend` ficou vazio, e
`nginx -t` falhou com `host not found in upstream "radar-backend"`. Na próxima recarga ou
reinício, o proxy não subiria.

No roteiro isso não aparece porque o nome do contêiner é igual ao do serviço. A correção é
reconectar com `--alias radar-backend`.

**Achado 4: o Nginx só resolve o nome ao iniciar.** Reconectamos o backend sem `--ip`, e
ele voltou com outro IP, `172.23.10.2`. O DNS já mostrava o endereço novo, mas o proxy
continuou mandando para `172.23.10.20` e respondeu 502 (desta vez em 14,3 s). Voltou a
funcionar com `nginx -s reload`, que resolve o nome de novo.

Lição de operação: num ambiente onde os IPs mudam, o proxy precisa reler o DNS (`resolver`
com validade curta) ou usar um balanceador que acompanhe os destinos pelo health check.

### Desafio 4: acesso administrativo por bastion

![Captura 3d](captura-3d-bastion.png)

Um contêiner efêmero (`--rm`) com o cliente `psql`, ligado só à `backend-net`, entrou no
banco. O `\l` listou o banco `radarenem`, e a consulta mostrou o bastion com o IP
`172.23.20.2`. Ele existe só durante o comando e não deixa porta aberta. A senha veio do
`.env` pela variável `PGPASSWORD`, sem aparecer no comando nem no histórico.

O mesmo contêiner na `frontend-net` não encontrou o banco nem pelo nome (`could not
translate host name`) nem pelo IP (`timeout expired`).

## 7. Correlação: redes Docker e redes na nuvem

| No laboratório | Na nuvem (AWS / Azure) | O que o laboratório mostrou |
| --- | --- | --- |
| `frontend-net` | Sub-rede pública com rota para o Internet Gateway | O backend herdou dela a rota padrão. No laboratório, o app fica na rede de entrada; no Incremento 4 ele vai para uma sub-rede privada |
| `backend-net` (`internal: true`) | Sub-rede privada sem rota `0.0.0.0/0` | Banco sem saída (`Network unreachable`) e sem entrada pela rede do proxy. O hospedeiro, porém, ainda o alcança |
| DNS embutido (`127.0.0.11`) | Route 53 Private Hosted Zone ou Azure Private DNS | Cada rede tem sua própria visão de nomes. O Nginx guarda o IP resolvido ao iniciar |
| Contêiner efêmero (Desafio 4) | Bastion ou AWS Systems Manager Session Manager | Acesso só durante a manutenção, sem porta aberta |
| `iptables` do Docker entre redes | Grupos de segurança e ACLs de rede | É o que bloqueia o proxy → banco mesmo com rota pelo hospedeiro |
| Proxy Nginx publicado | Application Load Balancer | O balanceador precisa repassar WebSocket e manter cada usuário na mesma instância |

## 8. Incremento 4: arquitetura de rede do Radar ENEM

O Radar ENEM roda hoje no Replit, um PaaS (`docs/av6/nuvem.md`). Esta é a especificação de
rede para hospedá-lo numa VPC, com o bloco 10.20.0.0/16. O desenho segue o do roteiro, com
ajustes para o que o laboratório e as aulas anteriores mostraram sobre o aplicativo.

### 8.1 Plano de endereçamento

| Camada | CIDR | IPs totais / utilizáveis | Tipo | Finalidade no Radar ENEM |
| --- | --- | --- | --- | --- |
| Entrada | 10.20.1.0/24 | 256 / 251 | Pública | Application Load Balancer (HTTPS 443, com certificado) e NAT Gateway |
| Aplicação | 10.20.2.0/24 | 256 / 251 | Privada, com saída por NAT | Contêineres do Radar ENEM (Streamlit, porta 8501, 1,5 GiB cada) e o pipeline de dados agendado (`scripts/`) |
| Dados | 10.20.3.0/24 | 256 / 251 | Privada isolada | PostgreSQL gerenciado, só com tabelas agregadas |
| Reserva | 10.20.11.0/24, 10.20.12.0/24, 10.20.13.0/24 | 256 / 251 cada | Iguais às de cima | Segunda zona de disponibilidade |

Em cada /24, o provedor reserva 5 endereços: o da rede, o do roteador, o do DNS, um para
uso futuro e o de broadcast. Por isso sobram 251.

A reserva para a segunda zona é necessária: o balanceador da AWS e o grupo de sub-redes do
banco gerenciado exigem sub-redes em pelo menos duas zonas. Ela também permite manter o
serviço se uma zona cair.

**O que muda em relação ao roteiro:**

- A camada de dados guarda **só agregados** que já passaram pelo piso de grupo
  (`docs/privacidade.md`, R3 e R4). Os microdados brutos ficam num bucket privado (Aula 8)
  e nunca vão para o repositório (R1).
- Nada do que o usuário digita é gravado (R6). O banco não recebe dados pessoais.
- O banco, que o app não usa hoje, entra por um motivo medido. Na Aula 8, cada instância
  ocupou cerca de 1,15 GiB porque carrega os artefatos inteiros na memória. Consultas
  indexadas num banco reduziriam esse custo por instância.

### 8.2 Tabelas de rotas

| Tabela | Sub-rede | Destino | Próximo salto | Efeito |
| --- | --- | --- | --- | --- |
| Pública | 10.20.1.0/24 | 10.20.0.0/16 / 0.0.0.0/0 | local / Internet Gateway | Recebe os usuários e dá saída ao NAT |
| Privada (app) | 10.20.2.0/24 | 10.20.0.0/16 / 0.0.0.0/0 / lista de prefixos do S3 | local / NAT Gateway / endpoint de gateway S3 | Sem entrada externa. Sai para a internet só iniciando a conexão. Chega aos buckets sem passar pela internet |
| Privada (dados) | 10.20.3.0/24 | 10.20.0.0/16 | local | Sem rota para fora da VPC |

### 8.3 Grupos de segurança

A rota define para onde o tráfego pode ir. O grupo de segurança define quem pode conectar
em cada serviço. O achado 2 mostrou que uma rota sozinha não basta.

| Grupo | Entrada | Saída |
| --- | --- | --- |
| `sg-alb` | 443 de qualquer origem (80 só para redirecionar a 443) | 8501 para `sg-app` |
| `sg-app` | 8501 só de `sg-alb` | 5432 para `sg-db`; 443 para a internet (pipeline, via NAT) e para o S3 |
| `sg-db` | 5432 só de `sg-app` | Nenhuma |

A administração é feita pelo Session Manager, sem porta 22 aberta e com cada sessão
registrada, como no Desafio 4.

**Requisitos do balanceador para o Radar:**

- repassar WebSocket (achado 1);
- manter cada usuário na mesma instância, pois o Streamlit guarda a sessão na memória
  (Aula 7);
- tempo de inatividade maior que o padrão de 60 s;
- usar `/_stcore/health` no health check, lembrando que ele responde `ok` mesmo sem os
  artefatos (Aula 7). Os destinos são acompanhados pelo health check, não por um DNS
  guardado em memória (achado 4).

### 8.4 Diagrama da VPC

![Diagrama da VPC](diagrama-vpc.png)

As setas contínuas azuis são a entrada dos usuários. As tracejadas laranja são a saída para
a internet, que só a sub-rede da aplicação tem. As roxas são o tráfego de dados dentro da
VPC. As tracejadas cinza são a administração.

## 9. Análise e defesa da arquitetura

**Isolamento em camadas: por que o proxy não conseguiu pingar nem resolver o banco, e o
que impede um invasor no Nginx de chegar ao PostgreSQL?** São dois bloqueios
independentes:

- **Nome.** O DNS embutido do Docker só responde com contêineres que estão numa rede em
  comum com quem pergunta. O proxy está só na `frontend-net`, e o banco só na
  `backend-net`. Para o proxy, `radar-db` não existe (`bad address`, `SERVFAIL`).
- **Pacote.** O proxy tem uma única interface (172.23.10.10/24), e sua rota padrão aponta
  para o hospedeiro (172.23.10.1). Um pacote para 172.23.20.50 chega ao hospedeiro, mas as
  regras de firewall que o Docker cria descartam o tráfego entre redes diferentes e
  qualquer tráfego que tente entrar ou sair de uma rede `internal`. Resultado: 100% de
  perda no ping e `timed out` na porta 5432.

Um invasor que tome o Nginx herda exatamente esses limites: não descobre o nome nem
alcança o IP do banco. Para chegar ao PostgreSQL, precisaria primeiro comprometer o
backend, que é o único contêiner nas duas redes. Por isso o backend merece atenção:

- a imagem não tem `ping`, `nc` nem `ip`, o que dificulta um invasor explorar a rede;
- o processo roda sem root (Aula 7);
- num uso real, a aplicação acessaria o banco com um papel só de leitura (Aula 9).

O achado 2 mostra o limite do modelo. Quem controla o servidor do Docker chega ao banco
mesmo assim. Esse acesso precisa ser restrito e ter senha forte, que é o papel do grupo de
segurança na nuvem.

**Exposição mínima e NAT: por que o PostgreSQL numa sub-rede pública viola a exposição
mínima, e qual é o papel do NAT Gateway?** Uma sub-rede é pública porque tem rota para o
Internet Gateway. Um banco ali, com IP público, pode ser alcançado por qualquer endereço da
internet. Robôs varrem a porta 5432 o tempo todo. A senha passaria a ser a única barreira,
e ela não protege contra:

- tentativas de senha em massa;
- falhas no próprio protocolo de autenticação do PostgreSQL;
- negação de serviço;
- um erro de configuração que libere o acesso.

O princípio da exposição mínima diz que cada componente fica acessível só a quem sua
função exige. O banco serve à aplicação, e não aos usuários. Na sub-rede isolada não existe
caminho de rede vindo de fora, então a senha passa a ser uma segunda camada, e não a
única. O laboratório mostrou as duas camadas: sem rota (`Network unreachable`) e sem nome
(`bad address`).

O **NAT Gateway** dá à sub-rede privada da aplicação **saída** para a internet, sem dar
**entrada**. Quando o pipeline baixa os microdados do INEP:

1. a rota `0.0.0.0/0` da sub-rede privada leva o pacote ao NAT Gateway, na sub-rede
   pública;
2. o NAT troca o IP de origem privado (10.20.2.x) pelo seu IP público fixo e envia o
   pacote pelo Internet Gateway;
3. o NAT guarda a conexão numa tabela, e a resposta do INEP volta pelo mesmo caminho até a
   instância que pediu.

Uma conexão iniciada de fora não encontra entrada, pois não há nada na tabela e a instância
não tem IP público. A sub-rede de dados nem tem rota para o NAT: o banco nunca baixa nada.
As atualizações do banco gerenciado ficam a cargo do provedor.

O NAT cobra por hora e por GB transferido, e os microdados do ENEM têm vários GB por
edição. Por isso, o tráfego dos buckets passa pelo endpoint de gateway do S3, que não usa o
NAT.

## 10. Conclusão

A rede em camadas funcionou com o aplicativo real:

- o usuário chega ao Radar ENEM só pelo proxy;
- o proxy não enxerga o banco, nem pelo nome nem pelo IP;
- o backend é a única ponte;
- o banco não tem saída para a internet.

Trocar o backend de exemplo pelo Streamlit revelou quatro pontos que o roteiro não mostra:

1. o proxy precisa repassar WebSocket;
2. `internal: true` não isola o banco do próprio hospedeiro;
3. `docker network connect` não devolve o nome do serviço criado pelo Compose;
4. o Nginx guarda o IP resolvido ao iniciar.

O Incremento 4 leva essas lições para a VPC 10.20.0.0/16:

- uma sub-rede pública só com o balanceador e o NAT;
- a aplicação e o pipeline numa sub-rede privada com saída controlada;
- os dados numa sub-rede sem rota externa;
- grupos de segurança que limitam cada porta à camada anterior;
- administração sem SSH aberto.

O desenho também respeita as regras de privacidade do projeto: só agregados no banco, nada
do usuário gravado e microdados num bucket privado.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `radar-enem-rede/docker-compose.yml`, `nginx.conf`, `exemplo.env` | Passos 2 e 3, com o Radar ENEM como backend |
| `radar-enem-rede/roteiro/nginx-roteiro.conf` | O `nginx.conf` do roteiro, usado no teste comparativo |
| `coletar.sh` | Executa o laboratório inteiro e grava as evidências |
| `navegar_pelo_proxy.py` | Abre o app pelo proxy num navegador automatizado e confere o WebSocket |
| `evidencias/01` a `09` | Saídas completas dos comandos |
| `captura-*.png`, `diagrama-vpc.png` | Capturas 1 a 3, telas do navegador e diagrama da VPC |
