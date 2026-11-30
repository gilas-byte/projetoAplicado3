# Aula 3: Mini Radar ENEM com Python e Docker

Atividade da disciplina Computação em Nuvem (Prof. Felipe Sovernigo). Os arquivos
ficam em `Computação-em-Nuvem/mini-radar-enem/` e não alteram o aplicativo Streamlit do Radar ENEM.

## Integrantes do grupo

- Guilherme da Silva Anselmo
- Vinícius Joacir dos Anjos
- Samuel Silva de Rezende

## Como executar

Os comandos partem da pasta `mini-radar-enem/`.

Sem Docker:

```bash
python -m venv venv
source venv/bin/activate        # Windows PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Com Docker, usando a porta externa 8080 e duas variáveis de ambiente:

```bash
docker build -t radar-enem:v2 .
docker run --rm -p 8080:5000 -e AMBIENTE=producao -e VERSAO_APP=2.0 radar-enem:v2
```

Para gerar a evidência em `docs/evidencias/container-v2.txt` (o script constrói a
imagem, sobe um container temporário, consulta os endpoints e remove o container):

```bash
python coletar_evidencias.py
```

## Endpoints

| Rota | Resposta | Origem |
| --- | --- | --- |
| `/` | Projeto, disciplina e status | Etapa 1 |
| `/health` | `{"status": "healthy"}` | Etapa 1 |
| `/aluno/<nome>` | Nome, ambiente (`AMBIENTE`) e mensagem | Etapa 1 |
| `/nota/<int:nota>` | Nota e classificação em relação a 600 | Desafio v2 |
| `/info` | Versão (`VERSAO_APP`) e edições do ENEM no escopo do projeto | Desafio extra |

| Variável | Padrão no código | Usada em |
| --- | --- | --- |
| `AMBIENTE` | `desenvolvimento` | `/aluno/<nome>` |
| `VERSAO_APP` | `v2` | `/info` |

## Perguntas da entrega

### 1. O que foi necessário instalar e configurar para executar a aplicação sem Docker?

- Python 3 instalado no computador.
- Um ambiente virtual (`venv`) criado e ativado.
- Flask 3.x e as dependências dele, instalados com `pip install -r requirements.txt`.
- Os arquivos `app.py` e `requirements.txt`.
- Acesso a um repositório de pacotes (PyPI) durante a instalação.
- A porta 5000 livre no computador.
- Opcionalmente, as variáveis `AMBIENTE` e `VERSAO_APP`.

Quem recebe somente o `app.py` precisa reproduzir todos esses itens manualmente.

### 2. O que o Docker passou a empacotar ou padronizar?

| Item | Instrução no `Dockerfile` |
| --- | --- |
| Sistema de arquivos base com Python 3.12 | `FROM python:3.12-slim` |
| Diretório de trabalho | `WORKDIR /app` |
| Dependências Python | `COPY requirements.txt .` e `RUN pip install` |
| Código da aplicação | `COPY app.py .` |
| Porta documentada | `EXPOSE 5000` |
| Comando de inicialização | `CMD ["python", "app.py"]` |

Ficam fora da imagem: o kernel do host, o mapeamento de portas (`-p`), os valores das
variáveis de ambiente (`-e`), HTTPS, monitoramento e reinício em caso de falha.

A padronização não é total: `python:3.12-slim` e `Flask>=3.0,<4.0` aceitam
atualizações, então builds feitos em datas diferentes podem instalar versões
diferentes.

### 3. Se o container for executado em uma VM IaaS, quais responsabilidades ficam com a equipe?

- Sistema operacional da VM: configuração e correções de segurança.
- Instalação e atualização do Docker.
- Reconstrução da imagem quando a imagem base ou uma dependência recebe correção.
- Firewall, portas expostas, HTTPS e controle de acesso à VM.
- Reinício em caso de falha, logs, monitoramento e alertas.
- Backup, escala, variáveis de ambiente e segredos.
- Código e dados da aplicação.

O provedor cuida do data center, dos servidores físicos, da rede física e da
virtualização.

### 4. O que um PaaS poderia assumir automaticamente?

O conjunto exato depende da plataforma e do plano contratado.

- Sistema operacional, correções e runtime.
- Build e publicação a partir do repositório ou da imagem.
- Endereço público, HTTPS e roteamento até a porta da aplicação.
- Verificação de saúde (por exemplo, em `/health`) e reinício da instância.
- Coleta de logs e escala, quando o serviço oferece esses recursos.

A equipe continua responsável pelo código, pelos dados, pelas configurações, pelas
permissões de acesso e pela privacidade.

### 5. Por que Docker não pode ser classificado, sozinho, como IaaS, PaaS ou SaaS?

Docker é um software que empacota aplicações em imagens e as executa em containers.
IaaS, PaaS e SaaS são modelos de serviço: definem quais camadas um provedor entrega e
opera para o cliente. Instalar o Docker não transfere nenhuma camada a um provedor. A
mesma imagem pode rodar em um notebook, em uma VM IaaS ou em um PaaS que aceite
containers, e a divisão de responsabilidades muda conforme o local de execução.

## Questões das etapas

### Variável de ambiente em vez de valor no código

`AMBIENTE` muda entre desenvolvimento e produção. Como variável de ambiente, a mesma
imagem serve aos dois casos: o valor é informado no `docker run`, sem editar o código
nem reconstruir a imagem. Para senhas e chaves isso evita o versionamento no Git, mas
não substitui um gerenciador de segredos.

### Falha às 3h da manhã

| Modelo | Quem detecta e recupera |
| --- | --- |
| IaaS | A equipe, que precisa configurar o monitoramento e o reinício (por exemplo, `--restart unless-stopped`, que cobre a parada do processo, mas não um erro de lógica) |
| PaaS | A plataforma reinicia a instância nos casos que ela monitora; a equipe corrige falhas da aplicação |
| SaaS | O fornecedor do software; o usuário comunica o problema |

## Desafio extra

| Pedido | Implementação |
| --- | --- |
| Endpoint criado pelo grupo | `/info` |
| Segunda configuração por variável de ambiente | `VERSAO_APP` |
| Porta externa 8080 sem alterar o Python | `-p 8080:5000` |

Em um PaaS, seriam automatizados o `docker build`, o `docker run`, o mapeamento da
porta pública (normalmente HTTPS na 443) para a porta da aplicação e o reinício. As
variáveis `AMBIENTE` e `VERSAO_APP` continuariam definidas pela equipe, no painel ou no
arquivo de configuração da plataforma.

## IaaS x PaaS para o Radar ENEM

| Critério | IaaS | PaaS |
| --- | --- | --- |
| Controle do ambiente | Maior | Menor |
| Trabalho operacional | Maior | Menor |
| Escala | Configurada pela equipe | Oferecida pela plataforma, conforme o plano |
| Custo | Preço da VM somado ao tempo de operação da equipe | Preço do plano, com menos tempo de operação |

O PaaS atende melhor o projeto: o aplicativo não grava dados do usuário, lê artefatos
agregados e não exige controle do sistema operacional. A equipe já registrou essa
escolha para o aplicativo principal, publicado no Replit (DL-08 em
[`docs/decisoes/README.md`](../../../docs/decisoes/README.md) e
[`docs/av6/nuvem.md`](../../../docs/av6/nuvem.md)). Esse aplicativo usa Streamlit, sem
Docker; a API desta atividade é um exercício separado.

## Limitações

- A classificação de `/nota` é uma regra didática e não usa os microdados do ENEM.
- A nota 600 retorna `acima de 600`, porque o código do enunciado usa `>= 600`.
- `/nota` aceita qualquer inteiro não negativo, inclusive valores acima de 1000.
  Valores decimais e negativos retornam 404.
- `app.run` inicia o servidor de desenvolvimento do Flask, que não é indicado para
  produção.
