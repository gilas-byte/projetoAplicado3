# Aula 8: Armazenamento para o Radar ENEM

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo). Relatório técnico.

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

## 1. Ambiente e método

Laboratório local em 29/11/2026, com Docker 29.1.3 em Ubuntu 24.04 e SSD NVMe. Os
comandos do roteiro rodaram em contêineres `ubuntu:22.04`. Cada desafio também foi
aplicado ao Radar ENEM real (imagem `radar-enem-app:v3`, da Aula 7) e aos seus artefatos
agregados (3 arquivos Parquet e 3 JSON, 8,6 MB). As saídas completas estão em
`evidencias/`, um arquivo por desafio. No fim, os contêineres, os volumes e os backups
criados foram removidos (`evidencias/10-limpeza.txt`).

Os artefatos não estão no Git (`docs/privacidade.md`, R1). Os backups com cópias deles
ficaram fora do repositório e foram apagados ao final.

Única adaptação do roteiro: o passo 2.3 usa `docker run -it`, e o terminal disponível não
era interativo. Os mesmos comandos rodaram com `sh -c`.

## 2. Desafio obrigatório: persistência com Docker Volume

```
$ docker run --name radar-storage -v radar-dados:/dados ubuntu:22.04 sh -c 'echo "Radar ENEM - Aula 8" > /dados/versao.txt && cat /dados/versao.txt'
Radar ENEM - Aula 8
$ docker rm radar-storage
$ docker ps -a --filter name=radar-storage
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
$ docker run --rm -v radar-dados:/dados ubuntu:22.04 cat /dados/versao.txt
Radar ENEM - Aula 8
$ docker volume inspect radar-dados
...
        "Driver": "local",
...
        "Mountpoint": "/var/lib/docker/volumes/radar-dados/_data",
...
```

**O que aconteceu com o contêiner?** Foi removido e deixou de existir (`docker ps -a`
vazio).

**O que aconteceu com o arquivo?** Continuou no volume e foi lido por outro contêiner.

**Ciclo de vida.** O contêiner nasce e morre com a execução. O volume é um objeto
separado, no disco do hospedeiro (`/var/lib/docker/volumes/...`), e só deixa de existir
com `docker volume rm`. O dado acompanha o volume, não o contêiner.

## 3. Desafios explorados

Foram feitos os 10 desafios.

| Desafio | Realizado? | Principal descoberta | Evidência |
| --- | --- | --- | --- |
| Obrigatório: persistência | Sim | O arquivo sobreviveu à remoção do contêiner | `00-obrigatorio.txt` |
| 1. Filesystem x volume | Sim | `/tmp` sumiu com o contêiner. O Radar ENEM não grava nada no próprio filesystem e roda com ele somente leitura | `01-filesystem-volume.txt` |
| 2. Backup e restauração | Sim | Artefato apagado, página com "Artefato do módulo ausente", restauração do backup e hashes iguais aos de referência do projeto | `02-backup-restauracao.txt` |
| 3. Versionamento | Sim | Cada backup de 8 MB é uma versão; o projeto já identifica versões por hash e manifesto | `03-versionamento.txt` |
| 4. Compartilhamento | Sim | Produtor grava e consumidor lê; montado com `:ro`, o app não consegue alterar os dados | `04-compartilhamento.txt` |
| 5. Múltiplas instâncias | Sim | Escrita simultânea sem trava: contador em 21 em vez de 1000. Com `flock`: 1000. Duas instâncias do app leram o mesmo volume, 1,13 e 1,16 GiB cada | `05-multiplas-instancias.txt` |
| 6. Object storage | Sim | S3 no emulador local floci: versionamento, duas versões do mesmo backup, hash conferido no download, ciclo de vida aceito | `06-object-storage.txt` |
| 7. Desempenho | Sim | Volume e filesystem do contêiner gravaram a cerca de 700 MB/s; Parquet quase não comprime (3%) | `07-desempenho.txt` |
| 8. Retenção | Sim | Política por tipo de dado (seção 5) | `08-retencao.txt` |
| 9. Segurança | Sim | Usuário do app sem acesso ao arquivo restrito; nem root apaga artefato montado `:ro` | `09-seguranca.txt` |
| 10. Arquitetura | Sim | Seção 5 e diagrama | `diagrama.png` |

### Desafio 1: filesystem x volume

```
$ docker run --name radar-tmp ubuntu:22.04 sh -c 'echo "temporario" > /tmp/teste.txt && cat /tmp/teste.txt'
temporario
$ docker diff radar-tmp
C /tmp
A /tmp/teste.txt
$ docker run --rm ubuntu:22.04 cat /tmp/teste.txt
cat: /tmp/teste.txt: No such file or directory
```

O arquivo em `/tmp` ficou na camada gravável daquele contêiner. Outro contêiner da mesma
imagem não o vê, e ele some com `docker rm`. Em `/dados` (volume), o arquivo continuou
disponível.

**Radar ENEM.** Depois de abrir as páginas Início e Recorte territorial, o `docker diff`
mostrou só `A /dados`, o ponto de montagem. O app não grava nada no próprio filesystem.
Por isso ele também rodou com `--read-only` e apenas `/tmp` em memória: health check
`ok`, as duas páginas abertas e 1,16 GiB de memória, prova de que o Recorte territorial
carregou.

### Desafio 2: backup e restauração

O roteiro funcionou com `backup.txt`: apagado do volume e restaurado da cópia. No Radar
ENEM, os artefatos foram para um volume nomeado (`radar-artefatos`), e o app passou a
lê-los de lá.

```
$ docker run --rm -v radar-artefatos:/dados:ro -v ./lab/backup-radar:/backup ubuntu:22.04 tar czf /backup/artefatos-2026-11-29.tar.gz -C /dados .
$ docker run --rm -v radar-artefatos:/dados ubuntu:22.04 rm /dados/dist_territorial.parquet
$ python3 -B ./Computação-em-Nuvem/aula07-producao/simular_usuario.py territorial
territorial: pagina carregada; alertas: ['Artefato do módulo ausente. Rode scripts/etl.py e depois scripts/territorial.py.']
$ docker run --rm -v radar-artefatos:/dados -v ./lab/backup-radar:/backup:ro ubuntu:22.04 tar xzf /backup/artefatos-2026-11-29.tar.gz -C /dados ./dist_territorial.parquet
$ comparar com docs/deploy/artefatos.sha256
dist_notas.parquet: igual a referencia
dist_exata.parquet: igual a referencia
dist_territorial.parquet: igual a referencia
$ python3 -B ./Computação-em-Nuvem/aula07-producao/simular_usuario.py territorial
territorial: pagina carregada; alertas: nenhum
```

A conferência usou os hashes de `docs/deploy/artefatos.sha256`, os mesmos dos arquivos
publicados. Um backup só tem valor se a restauração for testada e o resultado conferido.

### Desafio 3: versionamento

Os arquivos `resultados_v1.txt` e `resultados_v2.txt` ficaram lado a lado no volume. No
projeto, cada backup comprimido tem 8 MB, e os manifestos registram a data de geração e o
commit do código que gerou cada artefato.

Manter versões é útil para voltar a uma versão anterior e auditar o que foi publicado,
principalmente quando entra uma nova edição do ENEM. Também aumenta o custo e a
complexidade: cada versão ocupa espaço inteiro (Parquet quase não comprime, desafio 7),
e sem regra de expiração as versões se acumulam. O ideal é guardar as versões dos
artefatos publicados e expirar as cópias intermediárias.

### Desafio 4: compartilhamento

O produtor gravou `compartilhado.txt` e o consumidor leu. No Radar ENEM, o produtor é o
pipeline ETL e o consumidor é o app. Com o volume montado `:ro`, o app não altera os
dados:

```
$ docker run --rm -v radar-artefatos:/dados:ro --user 1000 --entrypoint sh radar-enem-app:v3 -c 'ls /dados | head -3; touch /dados/teste'
touch: cannot touch '/dados/teste': Read-only file system
```

### Desafio 5: múltiplas instâncias

A instância B leu o que A gravou. Para medir o risco de escrita simultânea, A e B somaram
1 a um contador 500 vezes cada, ao mesmo tempo:

| Teste | Valor final do contador |
| --- | --- |
| Sem trava | 21 |
| Com `flock` | 1000 |

Sem trava, uma instância lia o arquivo no momento em que a outra o truncava para
regravar. Lia vazio e recomeçava a contagem do 1. O dado não só perdeu atualizações, ficou
errado.

Duas instâncias do app real, nas portas 5001 e 5002, leram o mesmo volume sem conflito,
porque só leem. Cada uma ocupou cerca de 1,15 GiB: os dados são carregados na memória de
cada processo, então escalar por instâncias multiplica a memória.

### Desafio 6: object storage

Não havia S3 no laboratório. A imagem do MinIO não está mais disponível no Docker Hub, e
foi usado o floci 2.3.0, um emulador local da API da AWS, em um contêiner próprio na
porta `127.0.0.1:4566`. O script `objeto_s3.py` (boto3) fez:

```
bucket criado: radar-enem-backups
versionamento ativado: ok
bloqueio de acesso publico: ok
enviado artefatos-2026-11-29.tar.gz: 8.3 MB, versao ce3c5701-e15e-4009-9045-1967ed61f745
enviado artefatos-2026-11-29-restaurado.tar.gz: 8.3 MB, versao 0cb3d339-3a64-4fda-bbe1-a104e6074ffc
...
download e conferencia
  versao 0cb3d339: sha256 244fdc32548f2ba1... = artefatos-2026-11-29-restaurado.tar.gz (metadado 244fdc32548f2ba1...)
  versao ce3c5701: sha256 755076a1aa336ad7... = artefatos-2026-11-29.tar.gz (metadado 755076a1aa336ad7...)

regras de ciclo de vida: ok
  regra lida de volta: versoes-antigas-30-dias
  regra lida de volta: exports-7-dias
```

**Limitação.** O emulador aceitou e devolveu as regras de ciclo de vida, mas o teste não
mostra objetos expirando, porque isso depende do passar dos dias. O emulador também não
reproduz custo, latência de rede nem durabilidade de um provedor real.

### Desafio 7: tamanho e desempenho

Gravação com `dd` e `conv=fsync`, uma execução por tamanho:

| Tamanho | Volume | Filesystem do contêiner |
| --- | --- | --- |
| 10 MB | 0,016 s (640 MB/s) | 0,016 s (642 MB/s) |
| 100 MB | 0,149 s (706 MB/s) | 0,146 s (717 MB/s) |
| 500 MB | 0,743 s (706 MB/s) | 0,749 s (700 MB/s) |

O tempo cresce de forma proporcional ao tamanho, e não houve diferença entre volume e
filesystem do contêiner: os dois estão no mesmo SSD. A diferença entre eles é de ciclo de
vida, não de velocidade, neste ambiente.

Compressão: 100 MB de zeros viraram 0,1 MB, mas os artefatos reais caíram só de 8,6 MB
para 8,3 MB, porque o Parquet já é comprimido.

**Limitações.** Uma execução por tamanho. A cópia de 500 MB levou 0,14 s porque o arquivo
ainda estava no cache de memória. O resultado vale para um SSD NVMe local; em nuvem, o
desempenho de um disco de bloco depende da classe contratada (IOPS e vazão), e o object
storage acrescenta a latência da rede.

### Desafio 9: segurança e permissões

```
$ docker run --rm -v radar-dados:/dados --entrypoint sh radar-enem-app:v3 -c 'id; cat /dados/restrito.txt; echo x > /dados/novo.txt'
uid=1000(radar) gid=1000(radar) groups=1000(radar)
cat: /dados/restrito.txt: Permission denied
sh: 1: cannot create /dados/novo.txt: Permission denied
$ docker run --rm -v radar-artefatos:/dados:ro ubuntu:22.04 sh -c 'id -un; rm /dados/dist_exata.parquet'
root
rm: cannot remove '/dados/dist_exata.parquet': Read-only file system
```

O app roda como usuário comum e não lê o arquivo administrativo (`chmod 600`, dono
root). A montagem `:ro` protege os artefatos até de um root dentro do contêiner.

**Ponto a melhorar.** Os artefatos no volume ficaram com permissão 644, legíveis por
qualquer usuário. O `dist_exata.parquet` guarda frequências que não podem ser publicadas
(R3); o ideal seria 640, com acesso só para o grupo do app.

## 4. Classificação dos dados do Radar ENEM

| Dado | Persistente? | Observação |
| --- | --- | --- |
| Artefatos agregados (ANALYTICS) | Sim | Fonte do app; versionados por hash e manifesto |
| Microdados (RAW) e TRUSTED | Sim | Fonte de reprodutibilidade, 7,5 GB; acesso só da equipe |
| Notas, renda e UF digitadas | Não | Só na sessão, por regra do projeto (RNF04, R6) |
| Logs do app | Por tempo limitado | Sem dados do usuário |
| Backups | Sim | Com retenção definida |
| Cache e arquivos temporários | Não | `/tmp` em memória |

## 5. Arquitetura final

| Tipo de dado | Modelo | Justificativa | Acesso | Retenção/backup |
| --- | --- | --- | --- | --- |
| Resultados estruturados (artefatos Parquet) | Object storage privado e versionado, com cópia local somente leitura em cada instância | Mudam raramente, são lidos inteiros na inicialização e não têm transação; não exigem banco | Pipeline grava; app só lê | Versão atual e anterior de cada edição; versões antigas expiram em 30 dias; backup diário |
| Arquivos exportados | Object storage, prefixo `exports/` | Hoje não existem. Se surgirem relatórios agregados, são arquivos a servir por link | App grava; usuário lê por link temporário | 7 dias; sem backup, pois podem ser gerados de novo |
| Backups | Object storage em outra conta ou região, versionado, sem acesso público | Isola o backup de um erro ou ataque na conta principal; o desafio 6 testou versionamento e integridade | Só a equipe | 30 dias de versões antigas, mais uma cópia offline com o PO |
| Logs | Serviço de logs da plataforma (stdout) | O contêiner não guarda nada; o log precisa sobreviver a ele | Equipe | 30 dias |
| Datasets e arquivos grandes (RAW, TRUSTED) | Object storage em classe fria | Grandes, raramente lidos, só pelo pipeline; armazenamento barato | Só o pipeline e a equipe | Permanente, conferidos por SHA-256 |

O diagrama abaixo mostra como os dados circulam entre os componentes.

![Arquitetura de armazenamento proposta](diagrama.png)

## 6. Perguntas do relatório técnico

**1. Por que o filesystem do contêiner não deve ser tratado como persistência?** Porque
ele some com o contêiner (desafio 1), e o contêiner é descartável: é recriado a cada
nova versão, a cada falha (Aula 7) e a cada escala.

**2. Qual evidência mostrou mais claramente que o volume preservou os dados?**
`docker ps -a` vazio depois de `docker rm radar-storage`, seguido da leitura de
`versao.txt` por outro contêiner. No projeto, foi a restauração do artefato territorial
com o hash igual ao de referência.

**3. Quando usar object, file ou block storage?** Object storage para arquivos inteiros
lidos e gravados de uma vez: artefatos, backups, exports e datasets (desafio 6). File
storage quando várias instâncias precisam montar a mesma pasta, como no desafio 5, mas
com cuidado com escrita simultânea. Block storage para o disco de uma VM ou de um banco,
que precisa de baixa latência e acesso por um só servidor.

**4. Que dados precisam de persistência?** Os artefatos agregados, os microdados e a
TRUSTED, os backups e os logs por um período.

**5. Que dados poderiam ser temporários?** O que o usuário digita (por regra, nunca
persiste), o cache em memória, os arquivos em `/tmp` e os exports, que podem ser gerados
de novo.

**6. Qual estratégia de backup?** Regra 3-2-1: os artefatos no bucket principal, uma
cópia diária em outro bucket (outra conta ou região) e uma cópia offline com o PO. Teste
de restauração a cada nova edição do ENEM, com conferência de hash, como no desafio 2.

**7. Como retenção e versionamento afetam custo e operação?** Cada versão ocupa espaço
cheio, e o Parquet quase não comprime (desafio 7). Sem regra de expiração, o custo cresce
sem limite. Com regras de ciclo de vida (desafio 6), a operação fica previsível, mas
alguém precisa definir e revisar a política: a equipe, a partir dos requisitos do produto
e da LGPD.

**8. Quais riscos aparecem com vários serviços no mesmo armazenamento?** Perda e
corrupção de dados por escrita simultânea (desafio 5: 21 em vez de 1000), leitura de um
arquivo pela metade durante uma atualização e um serviço apagando ou alterando o dado de
outro. Mitigações: um só escritor, leitores com `:ro`, trava ou banco de dados com
transações, e publicação de uma versão nova em vez de sobrescrever a atual.

**9. Quais controles de segurança deveriam existir?** Menor privilégio (desafio 9): o app
só lê, o pipeline só grava os artefatos, só a equipe acessa microdados e backups. Bucket
sem acesso público, criptografia em repouso e em trânsito, credenciais fora do código,
permissão 640 para o `dist_exata.parquet` e registro de quem acessou os dados.

**10. O que mudaria com muitos usuários e muito mais dados?** O app deixaria de carregar
os dados inteiros em cada instância: com 1,15 GiB por instância (desafio 5), escalar
multiplica a memória e o custo. Seria melhor um serviço de consulta compartilhado ou
artefatos menores, por edição e UF, lidos sob demanda do object storage. Os microdados
iriam para object storage, com o pipeline rodando na nuvem, e os logs e métricas iriam
para um serviço central.

## 7. Conclusão técnica

Os experimentos confirmaram que o Radar ENEM já é uma aplicação sem estado: não grava no
próprio filesystem, roda com ele somente leitura e não persiste o que o usuário digita.
Por isso a pergunta de armazenamento é sobre os dados que o app consome: os artefatos
agregados, os microdados e os backups. Para esses, o modelo adequado é object storage
privado e versionado, com cópia somente leitura junto ao app.

Três resultados guiaram a proposta. A restauração com conferência de hash mostrou que o
backup precisa ser testado, não só feito. O teste de escrita simultânea mostrou o custo
de vários escritores, o que justifica um único escritor (o pipeline) e leitores `:ro`.
As duas instâncias com mais de 1 GiB cada mostraram que, para crescer, o projeto precisa
reduzir o que cada instância carrega, e não só adicionar instâncias.
