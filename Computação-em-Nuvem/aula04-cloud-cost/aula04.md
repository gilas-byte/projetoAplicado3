# Aula 4: Cloud Cost Challenge do Mini Radar ENEM

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo).

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

## 1. Execução e consumo observado

Imagem `radar-enem:v2` da Aula 3, executada com
`docker run -d --name radar-enem -p 5000:5000 radar-enem:v2`. Os endereços `/` e
`/nota/650` responderam 200. Medição de 29/11/2026 em um computador local com 8 CPUs.
O registro completo está em `evidencias/docker-stats.txt`.

| Métrica | Sem carga | Durante a carga | Interpretação |
| --- | --- | --- | --- |
| CPU | 0,01% | 45% a 53% | Cerca de meio núcleo (100% equivale a um núcleo) com um cliente em sequência |
| Memória | 21,5 a 22,2 MiB | 22,6 a 23,6 MiB | Quase estável; a aplicação não acumula dados |
| NET I/O (entrada / saída) | 5,2 kB / 1,9 kB | até 8,1 MB / 7,1 MB (acumulado) | Cresce com as requisições, cerca de 0,6 kB por sentido em cada uma |
| BLOCK I/O (leitura / escrita) | 0 B / 0 B | 0 B / 176 kB | Disco quase não é usado |

Carga: o script do enunciado (`carga.py`, 1000 requisições) levou 2,2 s. Como isso é
curto para o `docker stats`, ele foi repetido sem intervalo durante as 15 amostras.

Latência local: média de 4,6 ms e p95 de 6,3 ms (219 requisições por segundo). Uma
medição anterior no mesmo dia deu média de 2,5 ms, então o valor varia entre execuções.

Limites da medição: não é um benchmark. Há um único cliente, o endpoint é trivial, o
contêiner não tinha limite de CPU ou memória, o servidor é o de desenvolvimento do Flask
e o computador não equivale às VMs das alternativas.

## 2. Dimensionamento

Os valores de demanda são premissas do grupo para o exercício, não medições.

| Questão | Resposta do grupo |
| --- | --- |
| Carga esperada | Baixa na maior parte do ano, com picos |
| Usuários / requisições | Normal: 500 visitas por dia. Pico: 5.000 visitas por dia, 10 requisições por visita, 20% na hora mais cheia (cerca de 2,8 requisições por segundo) |
| Disponibilidade | 99% ao mês (até 7,2 h fora do ar em 30 dias) |
| Crescimento dos dados | Pequeno: uma edição do ENEM por ano. A API atual não armazena dados |
| Uso constante ou sazonal? | Sazonal: provas e divulgação dos resultados |
| Tempo de resposta aceitável | Até 3 s (RNF02 do projeto) |

## 3. Estimativa de custo

Cálculo: preço por hora x horas por dia x dias no mês (`custo.py`).

Cenários da etapa 5, com a saída do script em `evidencias/custos.txt`:

| Cenário | Preço/h | Horas/dia | Dias/mês | Custo |
| --- | --- | --- | --- | --- |
| A | R$ 0,20 | 24 | 30 | R$ 144,00 |
| B | R$ 0,20 | 8 | 30 | R$ 48,00 |
| C | R$ 0,40 | 24 | 30 | R$ 288,00 |

Alternativas do desafio (as letras não correspondem às dos cenários acima). O enunciado
não define o valor do "uso" no PaaS. O grupo assumiu R$ 60 por mês, proporcional à
demanda.

| Alternativa | Cálculo | Mês | Demanda dobrada | Orçamento de R$ 300 |
| --- | --- | --- | --- | --- |
| A: VM 2 vCPU, 4 GB | 0,20 x 24 x 30 | R$ 144 | R$ 144, se uma VM bastar | Dentro |
| B: VM 4 vCPU, 8 GB | 0,40 x 24 x 30 | R$ 288 | R$ 288, se uma VM bastar | Dentro, sobram R$ 12 |
| C: PaaS | 80 + 60 | R$ 140 | 80 + 120 = R$ 200 | Dentro |

Sensibilidade da alternativa C: ela é mais barata que A enquanto o uso ficar abaixo de
R$ 64, e cabe no orçamento enquanto o uso não passar de R$ 220.

## 4. Ficha de decisão arquitetural

| Item | Preenchimento |
| --- | --- |
| Modelo de implantação | Público |
| Modelo de serviço | PaaS (alternativa C) |
| Computação | Uma instância do contêiner `radar-enem:v2`; segunda instância só se as métricas pedirem |
| Armazenamento | Apenas a imagem do contêiner; nenhum volume persistente |
| Banco de dados | Nenhum: a API não grava nem consulta dados |
| Custo mensal estimado | R$ 140 (R$ 80 fixos e R$ 60 de uso presumido) |
| Principal risco | Custo de uso acima do presumido |
| Como reduzir custo? | Limitar o número de instâncias, criar alerta de gasto, reduzir a instância fora do pico se a plataforma permitir e revisar a fatura todo mês |
| Alternativa rejeitada | B, VM de 4 vCPU e 8 GB |

## 5. Diagrama

![Arquitetura escolhida](diagrama.png)

## 6. Justificativa

**Escolhida: C (PaaS).** A aplicação é pequena e sem estado. A plataforma assume sistema
operacional, HTTPS e reinício, o que reduz o trabalho de uma equipe de três pessoas. O
custo presumido (R$ 140) é próximo ao da VM pequena e deixa R$ 160 de folga.

**Rejeitada: B (VM maior).** Consome 96% do orçamento e é muito maior que o observado
(cerca de 23 MiB de memória e meio núcleo). Sobram R$ 12, insuficientes para qualquer
outro item.

**Também comparada: A (VM pequena).** É viável e tem preço previsível. Se o uso do PaaS
passar de R$ 64, A fica mais barata. Não foi escolhida porque a equipe teria de cuidar de
sistema operacional, Docker, firewall, HTTPS, reinício e monitoramento.

Antes de produção, o servidor de desenvolvimento do Flask deve ser trocado por um
servidor WSGI, como o Gunicorn.

## 7. Apresentação (até 2 minutos)

- **Por que essa arquitetura?** API pequena e sem estado; o PaaS reduz a operação.
- **Como estimaram o custo?** Preço por hora x horas x dias para as VMs; para o PaaS,
  R$ 80 fixos mais R$ 60 de uso, que é uma premissa nossa.
- **Principal risco?** O uso passar do presumido e o custo subir.
- **E se a demanda dobrasse?** O pico iria a cerca de 5,6 requisições por segundo, bem
  abaixo das 219 medidas localmente. O custo presumido iria a R$ 200, e nesse caso a VM
  pequena (R$ 144) sairia mais barata.
- **Como reduzir o custo?** Limitar instâncias, usar alerta de gasto e comparar a fatura
  com a VM pequena todo mês.
