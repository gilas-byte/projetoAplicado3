# Aula 9: Banco de dados relacional com PostgreSQL (Mini Radar ENEM)

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo).

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

Laboratório local em 29/11/2026: Docker 29.1.3 e PostgreSQL 16.15 (imagem `postgres:16`),
somente com dados fictícios.

> Correção de 29/11/2026: as senhas foram retiradas deste material. Nas evidências aparecem como `***`, e o script atual lê a senha do ambiente ou gera uma na execução. As saídas registradas são da execução original. Todos os passos estão no script `coletar.sh`, que grava as
saídas completas em `evidencias/`. O SQL executado está em `sql/`.

## 1. Objetivo do experimento

Criar um banco relacional de demonstração para o Mini Radar ENEM, com provas e questões,
consultá-lo com SQL e comprovar que os dados sobrevivem à remoção do contêiner porque
ficam num volume Docker. Também avaliamos o backup lógico e a segurança da configuração
proposta no roteiro.

## 2. Volume e PostgreSQL

### Adaptações ao roteiro

| Roteiro | Executado | Motivo |
| --- | --- | --- |
| Contêiner `radar-db` e volume `radar-db-dados` | `radar-enem-pg` para os dois | Os dois nomes já existiam neste computador, de outra atividade. O volume antigo contém um banco de 16/10 e não foi alterado |
| `-p 5432:5432` | `-p 127.0.0.1:5433:5432` | A 5432 do computador já estava em uso por outro banco. Além disso, publicar só em `127.0.0.1` impede o acesso de outras máquinas da rede (seção 8) |
| `docker exec -it ... psql` e digitar o SQL | `docker exec -i ... psql -a < sql/arquivo.sql` | O terminal usado não é interativo. A opção `-a` mostra cada comando antes do resultado, como numa sessão digitada |

O SQL é o do roteiro, sem mudanças.

### Comandos

```
docker --version
docker volume create radar-enem-pg
export POSTGRES_PASSWORD="$(openssl rand -hex 24)"
docker run -d --name radar-enem-pg \
  -e POSTGRES_USER=radar -e POSTGRES_PASSWORD -e POSTGRES_DB=radar \
  -p 127.0.0.1:5433:5432 \
  -v radar-enem-pg:/var/lib/postgresql/data \
  postgres:16
docker ps
docker logs radar-enem-pg
```

Resultado (`evidencias/01-volume-e-postgres.txt`):

```
NAMES           IMAGE         STATUS        PORTS
radar-enem-pg   postgres:16   Up 1 second   127.0.0.1:5433->5432/tcp

Montagem: volume radar-enem-pg -> /var/lib/postgresql/data
```

O log mostra a criação do banco pelo `initdb` e, ao final, `database system is ready to
accept connections`. O próprio `initdb` avisa: `enabling "trust" authentication for local
connections`. Esse aviso é tratado na seção 8.

## 3. Tabelas e consultas SQL

As tabelas `provas` e `questoes` foram criadas e preenchidas com os comandos dos passos 5 e
6 do roteiro (`sql/01-tabelas.sql` e `sql/02-dados.sql`). O `\d questoes` confirma as
restrições:

```
Indexes:
    "questoes_pkey" PRIMARY KEY, btree (id)
Check constraints:
    "questoes_dificuldade_check" CHECK (dificuldade = ANY (ARRAY['baixa'::text, 'média'::text, 'alta'::text]))
Foreign-key constraints:
    "questoes_prova_id_fkey" FOREIGN KEY (prova_id) REFERENCES provas(id)
```

Consultas do passo 7 (`evidencias/02-tabelas-e-consultas.txt`):

```
SELECT * FROM provas;
 id | ano  |     nome
----+------+--------------
  1 | 2025 | ENEM regular
  2 | 2024 | ENEM regular
(2 rows)

SELECT * FROM questoes;
 id | prova_id |  assunto   |                    enunciado                    | dificuldade
----+----------+------------+-------------------------------------------------+-------------
  1 |        1 | Ecologia   | Questão demonstrativa sobre ecossistemas        | média
  2 |        1 | Matemática | Questão demonstrativa sobre funções             | alta
  3 |        2 | Ecologia   | Questão demonstrativa sobre cadeias alimentares | baixa
(3 rows)
```

Captura da consulta com JOIN. A imagem foi gerada a partir da saída do terminal gravada
em `evidencias/02-tabelas-e-consultas.txt`:

![Consulta JOIN](captura-join.png)

**Papel de `prova_id`.** É a chave estrangeira que liga cada questão à prova de que ela
faz parte. Ela guarda o `id` de uma linha de `provas`, e o banco só aceita valores que
existam lá (desafio C). O JOIN usa essa coluna para buscar o `ano` da prova. Assim, o ano
fica gravado uma vez só, na tabela `provas`, e não precisa ser repetido em cada questão.

## 4. Persistência após recriar o contêiner (desafio obrigatório)

O contêiner foi removido com `docker rm -f radar-enem-pg`, mantendo o volume, e criado de
novo com o mesmo comando (`evidencias/03-persistencia.txt`):

```
Contêiner antes: id=8e9ccc60aad1 criado=2026-11-29T21:47:08.66780342Z
$ docker rm -f radar-enem-pg
$ docker volume ls --filter 'name=^radar-enem-pg$'
local     radar-enem-pg
$ docker run -d --name radar-enem-pg ... postgres:16
Contêiner depois: id=08b5552db224 criado=2026-11-29T21:47:10.763025547Z
PostgreSQL Database directory appears to contain a database; Skipping initialization
```

O contêiner é outro, com outro id, mas o volume é o mesmo.

![Consulta após recriar o contêiner](captura-persistencia.png)

O contêiner novo encontrou o banco no volume e não criou outro, como mostra a mensagem
`Skipping initialization`. As três questões continuaram lá.

**Achado: `docker rm -f` encerra o banco sem aviso.** O `-f` manda SIGKILL, e o
PostgreSQL não tem tempo de encerrar. Ao subir de novo, o log mostrou uma recuperação
automática:

```
LOG:  database system was interrupted; last known up at 2026-11-29 21:47:09 UTC
LOG:  database system was not properly shut down; automatic recovery in progress
LOG:  redo done at 0/1952130 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s
```

Nenhum dado se perdeu, porque o banco registra cada alteração no log de transações (WAL)
antes de aplicá-la, e esse log também está no volume. Ainda assim, a recuperação deixou
um efeito visível: a sequência dos ids de `questoes` pulou de 3 para 33. O PostgreSQL
reserva valores de sequência em blocos de 32 e, depois de uma queda, continua a partir do
fim do bloco. Por isso, as tentativas inválidas que vieram depois receberam os ids 34 (desafio
C), 35 (desafio D) e 36 (teste de CHECK). O 35 e o 36 aparecem nas mensagens de erro.

Repetimos o ciclo com `docker stop` antes do `docker rm`. Desta vez o log mostrou `received
fast shutdown request` e `database system is shut down`. Na volta não houve recuperação, e
a sequência continuou em 33. Em operação, o contêiner do banco deve ser parado com
`docker stop`.

## 5. Modelo de dados

```
provas                         questoes                              assuntos (desafio F)
+-----------------+            +----------------------------+        +------------------+
| id   PK  serial |<-----+     | id          PK  serial     |   +--->| id   PK  serial  |
| ano      int NN |      +-----| prova_id    FK  int NN     |   |    | nome  text NN UQ |
| nome     text NN|            | assunto         text NN    |   |    | area  text NN    |
+-----------------+            | enunciado       text NN    |   |    +------------------+
                               | dificuldade     text CHECK |   |
                               | assunto_id  FK  int NN     |---+
                               +----------------------------+
PK = chave primária, FK = chave estrangeira, NN = NOT NULL, UQ = UNIQUE
```

Cardinalidade: uma prova tem várias questões, e cada questão pertence a exatamente uma
prova (1:N). Com o desafio F, um assunto tem várias questões, e cada questão tem um
assunto (1:N).

## 6. Desafios adicionais

Fizemos os sete desafios (A a G), mais três testes extras de restrição.

| Desafio | Resultado | Evidência |
| --- | --- | --- |
| A. Filtro | `WHERE assunto = 'Ecologia'` devolveu as questões 1 e 3 | `04-desafios-a-d.txt` |
| B. Atualização | Questão 1 conferida antes (`média`), `UPDATE 1`, conferida depois (`baixa`) | `04-desafios-a-d.txt` |
| C. Integridade referencial | Rejeitado: `violates foreign key constraint "questoes_prova_id_fkey"`, `Key (prova_id)=(999) is not present in table "provas"` | `04-desafios-a-d.txt` |
| D. NOT NULL | Rejeitado: `null value in column "assunto" ... violates not-null constraint` | `04-desafios-a-d.txt` |
| Extra: CHECK | Dificuldade `'difícil'` rejeitada por `questoes_dificuldade_check` | `04-desafios-a-d.txt` |
| Extra: FK ao apagar | `DELETE FROM provas WHERE id = 1` rejeitado: `Key (id)=(1) is still referenced from table "questoes"` | `04-desafios-a-d.txt` |
| E. Backup lógico | `backup-radar.sql` com 3,9 KB, restaurado sem erro num banco novo, com o mesmo resultado do JOIN | `05-desafio-e-backup.txt` |
| F. Modelagem | Tabela `assuntos` criada e `questoes.assunto_id` (FK, NOT NULL) preenchida para as 3 questões | `06-desafio-f-assuntos.txt` |
| Extra: UNIQUE | Cadastrar `Ecologia` de novo foi rejeitado (`assuntos_nome_key`) | `06-desafio-f-assuntos.txt` |
| G. Segurança | Senha legível no `docker inspect`, usuário superusuário e acesso sem senha de dentro do contêiner. Papel só de leitura criado e testado | `07-desafio-g-seguranca.txt` |

Depois das quatro tentativas inválidas, `SELECT count(*) FROM questoes` continuou em 3:
o banco não gravou nenhum registro parcial.

**C. Por que o erro acontece.** A coluna `prova_id` tem `REFERENCES provas(id)`. Antes de
gravar, o banco procura a prova 999, não encontra e recusa a linha. Sem essa restrição, a
questão ficaria ligada a uma prova inexistente e sumiria dos resultados do JOIN. A mesma
regra impede o contrário: apagar uma prova que ainda tem questões.

**E. Restauração.** Um backup só tem valor se puder ser restaurado. Por isso, o arquivo
foi carregado num banco novo, `radar_restaurado`:

```
$ docker exec -i radar-enem-pg psql -U radar -d radar_restaurado -q -v ON_ERROR_STOP=1 < backup-radar.sql
$ docker exec radar-enem-pg psql -U radar -d radar_restaurado -c "SELECT q.id, p.ano, q.assunto FROM questoes AS q JOIN provas AS p ON p.id = q.prova_id;"
 id | ano  |  assunto
----+------+------------
  2 | 2025 | Matemática
  3 | 2024 | Ecologia
  1 | 2025 | Ecologia
(3 rows)
```

As linhas estão em outra ordem porque a consulta não tem `ORDER BY`. Depois do `UPDATE`
do desafio B, o banco não garante mais a ordem de inserção. O dump traz as tabelas, os
dados (`COPY`) e as restrições (PK e FK).

**F. Tabela `assuntos`.** `assuntos(id PK, nome UNIQUE, area)`, ligada a `questoes` por
`assunto_id`, que é FK e NOT NULL. Ela resolve três problemas do texto livre:

- grafias diferentes do mesmo assunto, como "Ecologia" e "ecologia";
- o nome repetido em cada questão;
- a falta de onde guardar dados do assunto, como a área do conhecimento.

A migração rodou numa transação (`BEGIN ... COMMIT`), e a consulta por área passou a usar
a chave:

```
         area         |  assunto   | questoes
----------------------+------------+----------
 Ciências da Natureza | Ecologia   |        2
 Matemática           | Matemática |        1
```

A coluna de texto `assunto` foi mantida para não quebrar as consultas do roteiro. Numa
migração real, ela seria removida depois que tudo passasse a usar `assunto_id`.

**G. Segurança.** Está na seção 8.

## 7. Diagrama

![Aplicação, banco e volume](diagrama.png)

## 8. Persistência, backup e segurança

### Persistência

O volume guarda os arquivos do banco fora do ciclo de vida do contêiner. O contêiner pode
ser removido, atualizado ou recriado, e os dados continuam (seção 4). O volume, porém,
ainda é um diretório no mesmo disco do computador. Se esse disco falhar, o volume se perde
junto.

### O volume removido

Para responder às perguntas 5 e 6 sem arriscar o volume da atividade, usamos um contêiner e
um volume descartáveis, `radar-enem-pg-teste` (`evidencias/08-volume-removido.txt`):

1. Carregamos o backup: 3 questões.
2. Removemos o contêiner e o volume e recriamos ambos com os mesmos nomes. Resultado:
   `ERROR: relation "questoes" does not exist`. O PostgreSQL criou um banco vazio, e os
   dados se perderam.
3. Carregamos o `backup-radar.sql` de novo. O JOIN voltou com as 3 questões.

Só foi possível recuperar porque o backup estava fora do volume.

### Backup

O `pg_dump` gera uma cópia lógica, em SQL, consistente no momento em que roda. Para ser um
backup de verdade, falta:

- guardá-la fora do computador do banco, num bucket com versionamento, como na Aula 8;
- repetir a cópia em horário fixo e manter várias versões datadas;
- testar a restauração com frequência, como fizemos aqui.

Um dump só volta até o momento em que foi feito. Para voltar a qualquer instante, seria
preciso arquivar o WAL ou usar um banco gerenciado com recuperação para um ponto no tempo.

### Segurança

O que o laboratório mostrou (`evidencias/07-desafio-g-seguranca.txt`):

| Constatação | Risco | Medida |
| --- | --- | --- |
| A senha usada na execução vinha do roteiro, em texto no comando, e aparece em texto puro no `docker inspect` (`POSTGRES_PASSWORD=***`) | Quem tem acesso ao Docker ou ao roteiro conhece a senha | Senha longa e aleatória, num gerenciador de segredos ou passada por arquivo (`POSTGRES_PASSWORD_FILE`), e nunca no Git |
| O usuário `radar` é superusuário (`rolsuper = t`) | Uma falha na aplicação vira controle total do banco | A aplicação usa um papel com o mínimo de privilégio. O papel `radar_leitura` conseguiu fazer SELECT. Recebeu `permission denied` no DELETE e `must be owner` no DROP TABLE |
| A imagem usa `trust` para o socket e o 127.0.0.1 de dentro do contêiner: uma senha errada foi aceita | Quem entra no contêiner entra no banco | Restringir o `docker exec` aos administradores |
| De fora, pela porta publicada, a imagem exige `scram-sha-256` | Funciona: com a senha errada, `password authentication failed`; com a certa, conectou | Manter |
| O roteiro publica `5432:5432` em todas as interfaces | Qualquer máquina da rede (ou da internet, numa VM) pode tentar senhas | Publicar só em `127.0.0.1` (feito aqui). Na nuvem, o banco fica numa rede privada, e o grupo de segurança aceita só o servidor da aplicação |

## 9. Respostas às perguntas

**1. Qual a diferença entre um arquivo CSV e um banco relacional neste cenário?** O CSV é
texto: aceita qualquer valor em qualquer coluna, e não liga uma questão à sua prova. A
aplicação teria de ler o arquivo inteiro para filtrar e de controlar sozinha quem escreve
ao mesmo tempo. O banco aplica regras na gravação: tipo, NOT NULL, CHECK, PK e FK. Ele
também responde consultas com filtro e JOIN, faz cada alteração inteira ou nenhuma
(transação) e atende vários usuários ao mesmo tempo com controle de acesso. Nos desafios C
e D, o banco recusou dados que um CSV teria aceitado.

**2. O que são tabela, registro, coluna, PK e FK?**

- **Tabela:** conjunto de dados de um mesmo tipo, como `provas`.
- **Registro (linha):** um item da tabela, como a prova 2024.
- **Coluna:** um atributo com tipo definido, como `ano INTEGER`.
- **PK (chave primária):** coluna que identifica cada registro de forma única e nunca é
  nula, como `provas.id`.
- **FK (chave estrangeira):** coluna que aponta para a PK de outra tabela e só aceita
  valores que existam lá, como `questoes.prova_id`.

**3. O que o JOIN fez na consulta?** Juntou cada linha de `questoes` à linha de `provas`
cujo `id` é igual ao seu `prova_id`. Assim, cada questão ganhou o `ano` da prova. Sem
o JOIN, a tabela `questoes` só mostraria o número 1 ou 2.

**4. Por que os dados sobreviveram à remoção do contêiner?** Porque o PostgreSQL grava em
`/var/lib/postgresql/data`, e esse diretório é o volume nomeado `radar-enem-pg`, que existe
fora do contêiner. O `docker rm` apaga a camada gravável do contêiner, mas não o volume. O
contêiner novo montou o mesmo volume e encontrou o banco (`Skipping initialization`).
Mesmo com o `rm -f`, que encerra o banco sem aviso, o WAL no volume permitiu a recuperação
sem perda.

**5. O que aconteceria se o volume fosse removido?** Os dados seriam perdidos. Testamos
com um volume descartável: depois de `docker volume rm`, o contêiner subiu com um banco
vazio e a consulta deu `relation "questoes" does not exist`. A única forma de recuperar
foi o `backup-radar.sql`.

**6. Persistência é o mesmo que backup? Justifique.** Não. Persistência mantém os dados
quando o contêiner é trocado, mas existe uma cópia só. Um `docker volume rm`, um `DELETE`
errado, uma falha de disco ou um ataque afetam essa única cópia. O desafio B mostra o
caso: o UPDATE foi gravado de forma persistente, e o valor antigo só existiria num backup
anterior. Backup é uma cópia separada, guardada em outro lugar e testada, que permite
voltar a um estado anterior. O teste da seção 8 mostrou que o volume se perdeu e o backup
trouxe os dados de volta.

**7. Que riscos existem ao usar credenciais simples e expor a porta do banco?** A porta
5432 aberta é encontrada por varreduras automáticas em minutos. Com uma senha simples ou
conhecida, como esta, que está num roteiro, alguém pode entrar por tentativa. Como o
usuário é superusuário, o invasor pode ler, alterar ou apagar tudo, criar contas e
sequestrar os dados. A senha ainda fica exposta no `docker inspect`, em históricos de
terminal e em arquivos de configuração. Por isso: o banco fica numa rede privada, o
firewall aceita só a aplicação, a senha é forte e guardada como segredo, e a aplicação usa
um papel com privilégio mínimo e conexão com TLS.

**8. Como o modelo poderia crescer para registrar usuários e desempenho por assunto?**
Seriam três tabelas novas:

- `usuarios(id PK, email UNIQUE, criado_em)`;
- `tentativas(id PK, usuario_id FK, prova_id FK, iniciada_em)`;
- `respostas(tentativa_id FK, questao_id FK, alternativa, correta, PK composta pelas duas
  FKs)`.

O desempenho por assunto sai de uma consulta, sem tabela própria: `respostas JOIN
questoes JOIN assuntos`, agrupando por usuário e assunto, com a taxa de acerto. Os índices
iriam nas FKs.

Isso, porém, mudaria a natureza do projeto. A regra R6 de `docs/privacidade.md` determina
que nada do que o usuário informa seja gravado em banco, arquivo ou log. Registrar usuários
e respostas seria tratamento de dados pessoais. Exigiria rever o R6, definir a base legal
na LGPD, o consentimento, o prazo de retenção e a exclusão a pedido, e criptografar os
dados. A extensão deve passar por essa revisão antes de qualquer código.

## 10. Conclusão técnica

O PostgreSQL em contêiner funcionou como banco relacional completo. As restrições (PK,
FK, NOT NULL, CHECK e UNIQUE) recusaram todas as gravações inválidas testadas, e o JOIN
reconstruiu a relação entre questões e provas.

O desafio obrigatório confirmou a persistência: o contêiner foi destruído e recriado, e os
dados continuaram no volume. O laboratório também mostrou dois limites:

- `docker rm -f` derruba o banco sem aviso. Ele se recupera pelo WAL, mas o certo é parar
  com `docker stop`.
- O volume é uma cópia única. Quando foi removido, só o `pg_dump` guardado fora dele trouxe
  os dados de volta.

A configuração do roteiro serve para estudo, mas não para produção: tem senha conhecida,
superusuário na aplicação e porta aberta em todas as interfaces. Mostramos a correção de
cada ponto: a porta publicada só no localhost, o papel só de leitura e a senha exigida
para conexões de fora.

O Radar ENEM do Projeto Aplicado hoje não precisa de banco. Ele lê arquivos agregados e
não grava nada do usuário. Um banco faria sentido se o projeto passasse a guardar dados
que mudam com o uso, e então valeriam as lições desta aula e as restrições de privacidade
do projeto.

## Arquivos

| Arquivo | Conteúdo |
| --- | --- |
| `coletar.sh` | Executa o laboratório inteiro e grava as evidências |
| `sql/` | SQL dos passos 5 a 7 e dos desafios |
| `evidencias/01` a `08` | Saídas completas dos comandos |
| `backup-radar.sql` | Backup lógico do desafio E, só com dados fictícios |
| `captura-join.png`, `captura-persistencia.png` | Consultas dos passos 7 e 8 |
| `diagrama.png` | Aplicação, banco e volume |
