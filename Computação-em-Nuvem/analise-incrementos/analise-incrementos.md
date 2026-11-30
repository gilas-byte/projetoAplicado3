# Análise dos Incrementos 1 a 7: trabalho incremental de Computação em Nuvem (Radar ENEM)

Disciplina Computação em Nuvem (Prof. Felipe Sovernigo). Integrantes: Guilherme da Silva
Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende. Análise feita em 29/11/2026.

> **Substituída em 30/11/2026.** Esta análise segue os 14 slides do Trabalho Incremental. A
> entrega final segue o Checklist Unificado (18 itens) e está em
> [`../entrega-final/`](../entrega-final/README.md), com o mapa dos itens e o PDF único
> gerado de `relatorio-nuvem.md` (issue #43, tarefa E). Este arquivo fica como registro; as
> atribuições da seção 4 não valem mais.

**Fontes consultadas:**

- os slides "Trabalho Incremental em Computação em Nuvem" (14 slides);
- a documentação do projeto na `main`: Plano de Trabalho (AV1), Decision Log, `docs/av6/nuvem.md`,
  `docs/deploy/replit.md`, relatório da AV6 e `docs/releases/`;
- as atividades das Aulas 3 a 13 (`Computação-em-Nuvem/`, PR #41).

**Escala usada na análise:**

- **Atendido:** a entrega existe e tem evidência no repositório;
- **Parcial:** existe, mas falta uma parte ou ela está espalhada em vários documentos;
- **Lacuna:** não existe.

## 1. Resumo

O slide 3 define o que a nota de Nuvem avalia: o ambiente que deixa o produto disponível,
seguro e observável. Esse ambiente existe e está documentado:

- o Radar ENEM está publicado no Replit (PaaS) desde 19/11/2026;
- o projeto tem decisões registradas, medições, monitor externo e procedimentos de deploy e
  rollback;
- os laboratórios das Aulas 5 a 13 aplicaram cada tema ao próprio app.

As lacunas não são de infraestrutura que falte. São de **consolidação**: as respostas
estão espalhadas por vários documentos, e três pontos precisam ser revistos antes da
entrega de 11/12:

- a estimativa de custo original;
- a decisão sobre manter o link no ar;
- a proteção da branch `main`.

| Incremento | Peso na nota (slide 13) | Situação | Principal ação pendente |
| --- | --- | --- | --- |
| 1. Arquitetura e custos | 20% (arquitetura e serviços) | Parcial | Reunir numa única ficha as respostas do slide 14 e revisar a estimativa de R$ 0,00 da AV1 |
| 2. Implantação inicial | 20% (implantação funcional) | Atendido | Nenhuma: apenas citar a comparação VM × PaaS × serverless já feita |
| 3. Armazenamento e dados | 15% | Atendido | Citar o teste de restauração da Aula 8, que muda o "Backup: Parcial" da AV6 para atendido |
| 4. Redes e segurança | 15% | Atendido, com 1 pendência | Proteger a branch `main` (só a conta admin pode) |
| 5. Monitoramento e custos | 10% | Parcial | Registrar o custo real do Billing e levar o alerta da Aula 13 ao runbook de produção |
| 6. Desempenho e cache | 10% | Atendido | Medir no Replit com algumas sessões simultâneas |
| 7. Produção e defesa | 10% (custos, documentação e rastreabilidade) | Parcial | Manter o link no ar até 11/12 e entregar uma arquitetura final única e coerente |

## 2. Análise por incremento

### Incremento 1: projeto da arquitetura em nuvem

**O que o slide pede:** diagrama, tabela de requisitos, serviços selecionados, estimativa
de custos, decisões e riscos. Pergunta-chave: qual arquitetura sustenta o Radar ENEM com
menor risco técnico e financeiro? O incremento se conecta com a AV1 (Plano de Trabalho).

**Evidências:**

- **Requisitos:** RNF01 a RNF05, com situação e evidência (relatório da AV6, cap. 2).
- **Serviços e modelo:** PaaS em nuvem pública, com os motivos de não usar IaaS nem
  serverless (`docs/av6/nuvem.md`, seção 1).
- **Decisões e alternativas:** DL-06 e DL-08. Streamlit Community Cloud e Hugging Face
  Spaces foram descartados porque publicam a partir do repositório e exporiam os artefatos
  (R1); a Azure, por configuração e custo.
- **Diagrama:** `docs/av6/relatorio/figuras/arquitetura_av6.svg`, com as camadas de dados,
  o repositório, a nuvem e o monitoramento.
- **Riscos:** dependência de uma conta pessoal e primeiro acesso lento (DL-06).
- **Estudo de custos da disciplina:** Aula 4 (Cloud Cost Challenge).

**Lacunas:**

1. **A estimativa de custo da AV1 nunca foi formalmente revista.** O Plano de Trabalho
   previa "Hospedagem em nuvem (camada gratuita): R$ 0,00" e citava o Streamlit Community
   Cloud e o Hugging Face Spaces. A produção real é uma Reserved VM no Replit, a cerca de
   US$ 15 por mês, paga com os créditos do plano Core do PO (DL-06, item 2). O custo para a
   equipe continua zero, mas só enquanto existir a assinatura pessoal do PO. Esse
   condicionante precisa aparecer na ficha.
2. **Não existe uma "Ficha do Incremento 1" única.** As seis perguntas do slide 14 têm
   resposta, mas em documentos diferentes.

| Pergunta do slide 14 | Resposta | Onde está |
| --- | --- | --- |
| Por que este provedor? | O Replit aceita os artefatos fora do Git num projeto privado (R1), e o plano Core do PO cobre a VM | DL-06 e DL-08 |
| Por que estes serviços? | PaaS: o app não tem estado e lê arquivos pequenos. A Reserved VM evita a partida a frio que o Autoscale teria | `nuvem.md`, seção 1 |
| O que fica público e privado? | Público: só o HTTPS do app. Privados: o projeto, os artefatos, os microdados e a TRUSTED | `nuvem.md`, seções 4 e 5; Aula 12 |
| Quanto custa manter ligado? | Cerca de US$ 15 por mês (US$ 0,0208 por hora), coberto por créditos | `nuvem.md`, seção 6 |
| Como evitar desperdício? | Revisão semanal do Billing, agente de IA com prompt fechado e decisão de desligar depois da entrega | `nuvem.md`, seção 6; Aula 13, seção 2.3 |
| Que risco técnico é mais crítico? | **Memória**: o pico de 1,22 GiB em 2 GB. Uma máquina de 1 GB cai por falta de memória, como o incidente simulado mostrou. Em seguida, a dependência de uma conta pessoal | Aula 13 (incidente); DL-06 |

**Ação:** escrever a ficha de uma página com a tabela acima e a revisão da estimativa da
AV1 (R$ 0,00 previsto contra cerca de US$ 15 por mês cobertos por créditos), com o motivo
da mudança.

### Incremento 2: primeira implantação funcional

**O que o slide pede:** serviço de hospedagem, variáveis de ambiente, processo de deploy,
URL pública com evidências e custo inicial, comparando VM, PaaS e serverless.

**Evidências:**

- publicação beta no Replit em 19/11/2026 (tag `v1.0-beta`) e versão final em 24/11 (`v1.0`; o último registro de publicação no repositório é o do PR #38 (24/11/2026, 10:59), anterior à tag);
- URL pública: <https://radarenem-projetoaplicado3-kirasapiens.replit.app>;
- processo de deploy passo a passo em `docs/deploy/replit.md`, com prompts fechados para o
  agente do Replit;
- variáveis de ambiente `RADAR_DIST_*`, documentadas no `.env.example` (Aula 13);
- custo inicial em `nuvem.md`, seção 6;
- comparação VM × PaaS × serverless em `nuvem.md`, seção 1. A opção por VM foi testada de
  verdade no laboratório IaaS com Docker da Aula 5.

**Situação:** atendido. O slide admite "dados reduzidos", mas a publicação já usa os
artefatos completos (12,6 MB).

### Incremento 3: armazenamento e persistência

**O que o slide pede:** diagrama raw → processed → analytics → app, volumetria e
retenção, controle de acesso, backup ou justificativa e custo de armazenamento. O ETL em
si não é avaliado.

**Evidências:**

| Camada do slide | No Radar ENEM | Volume | Onde e quem acessa |
| --- | --- | --- | --- |
| raw | RAW: zip e CSV do INEP, com hash versionado | 2,40 GB (zip); 7,51 GB (CSV) | Computador da equipe, só o ETL |
| processed | TRUSTED: Parquet ZSTD por edição | 374,3 MB | Computador da equipe |
| analytics | ANALYTICS: 5 artefatos agregados | 12,6 MB | Projeto privado do Replit, só o backend |
| app | Streamlit, sem gravação | Nada persistido (R6) | Público via HTTPS |

- Volumetria e camadas: relatório da AV6, cap. 3.
- Retenção e cópias: `nuvem.md`, seção 5.
- Custo de armazenamento: desprezível perto da VM (`nuvem.md`, seção 6).
- Backup e restauração: a Aula 8 apagou um artefato, restaurou do backup e conferiu os
  hashes com `docs/deploy/artefatos.sha256`. Testou também o versionamento num
  armazenamento de objetos; as regras de ciclo de vida foram aceitas pelo emulador, sem a
  expiração ser observada.
- Banco relacional, que o produto não usa hoje: experimentado na Aula 9.

**Lacunas menores:**

- o checklist da AV6 (`nuvem.md`, seção 8) ainda marca "Backup e restauração testados:
  Parcial". O teste da Aula 8 permite mudar para atendido;
- a RAW e a TRUSTED ficam no computador da equipe. A justificativa (reprodutíveis a partir
  do INEP, com hash) existe e deve ser citada explicitamente como "backup ou justificativa".

### Incremento 4: redes e segurança

**O que o slide pede:** só as portas necessárias expostas, credenciais fora do repositório,
variáveis de ambiente ou segredos, menor privilégio, armazenamento e banco protegidos e
matriz de permissões documentada. Regra inegociável: senha, token ou chave no GitHub é
problema crítico.

**Evidências:**

- **Portas:** uma única porta, 443 no Replit, com 80 redirecionando. A rede em camadas com
  banco isolado foi testada (Aula 11), e o banco ficou BLOQUEADO a partir da DMZ (Aula 13).
- **Credenciais:** gitleaks em todo o histórico limpo, com um falso positivo justificado.
  O gancho de pre-commit bloqueia chaves novas. O app não tem senha nem token (Aulas 12 e
  13).
- **Variáveis:** `.env` e `secrets.toml` no `.gitignore`; `.env.example` só com nomes.
- **Menor privilégio:** o processo roda como usuário `radar`, sem root, com dados somente
  leitura. Há a matriz IAM, a regra de Deny explícito e a auditoria de rotas (Aula 13).
- **Armazenamento protegido:** artefatos fora do Git, fora da imagem e fora do servidor web
  (Aula 12).

**Pendências:**

1. **A branch `main` não tem proteção no GitHub** (Aula 13). A revisão em PR exigida pelo
   Plano de Trabalho é combinada, não imposta. Só a conta admin do repositório pode
   corrigir.
2. **Riscos aceitos no Replit:** o `/_stcore/metrics` exposto, com contadores agregados, e
   a falta dos cabeçalhos CSP e X-Frame-Options. Os dois só têm correção com um proxy, que o
   Replit não oferece. Estão registrados na AV6 e na Aula 13.
3. **Conta pessoal única no Replit:** recomenda-se autenticação em dois fatores na conta
   do PO.

### Incremento 5: monitoramento e operação

**O que o slide pede:** logs de sucesso e erro, métricas de recursos, tempo de resposta,
indisponibilidade, alerta simples, relatório mensal estimado de custos e a resposta para
"o que fazer quando cair?".

**Evidências:**

- **Métricas:** painel de monitoramento do Replit, com pico de 838 MiB (41% de 2 GB) e
  CPU média de 16% (`docs/deploy/replit.md`).
- **Tempo de resposta:** p95 de 70 a 416 ms nas funções analíticas, medido no Shell do Replit
  (`docs/deploy/medicoes/replit-2026-11-19.json`, 4 CPUs visíveis); o tempo pela URL pública vem
  da medição externa (tarefa B da issue #43).
- **Indisponibilidade e alerta:** o workflow `monitor-producao.yml` checa o link a cada 3
  horas, inclusive se algum artefato pode ser baixado, e o GitHub avisa por e-mail quando
  falha.
- **"O que fazer quando cair?":** tabela de resposta a incidentes (`nuvem.md`, seção 7),
  RUNBOOK do contêiner (Aula 7) e incidente simulado com MTTR de 61 s (Aula 13).
- **Logs e métricas sob carga:** Aula 13, Desafio 2.1.

**Lacunas:**

1. **O relatório mensal de custos é só uma estimativa.** O plano previa revisão semanal do
   Billing, mas nenhum valor real foi registrado. **Ação:** anotar o consumo real do painel
   do Replit (novembro) ao lado da estimativa de US$ 15.
2. **O alerta especificado na Aula 13 não chegou à operação de produção.** Ele prevê
   checagem de 1 min, OOM e limite de memória, mas o monitor real roda a cada 3 horas.
   **Ação:** incluir o alerta na seção 7 do `nuvem.md` e, se possível, reduzir o intervalo
   do monitor.
3. **O Streamlit não registra requisições** (achado da Aula 13). Em produção, os logs de
   sucesso e erro por requisição dependem do que o Replit mostra no painel. Vale registrar
   essa limitação.

### Incremento 6: desempenho, cache e escalabilidade

**O que o slide pede:** consulta representativa, medição antes, melhoria, medição depois
e comparação entre desempenho e custo.

**Evidências:** este é o incremento mais completo.

- **Melhoria medida:** os artefatos saíram do `st.cache_data`, que copiava até 37 MB por
  clique, para o `st.cache_resource`. A página territorial caiu de **611 ms para 23 ms**
  (DL-10, PR #39).
- **Escolha da stack por benchmark:** DuckDB contra Polars, com dados reais, mediana de 5
  repetições, num orçamento de 2 núcleos e 1 GB (AV6, cap. 8).
- **Arquivo colunar e pré-cálculo:** Parquet ZSTD e CDFs pré-calculadas (camada ANALYTICS).
- **Publicação sem observador de arquivos**, para não gastar CPU vigiando a pasta.
- **Desempenho × custo:** VM compartilhada (US$ 15) contra dedicada (US$ 35) em `nuvem.md`.
  A Aula 13 mostrou que a memória não cresce com o número de usuários e que o gargalo em
  acessos simultâneos é a CPU.

**Lacuna:** o teste com 8 sessões simultâneas (4,5 a 5,1 s, acima da meta de 3 s) foi
local. **Ação:** repetir no Replit com 3 a 5 sessões, fora do horário de uso, para saber se
a VM de 0,5 vCPU atende a picos.

### Incremento 7: produção e defesa

**O que o slide pede:** URL pública funcional, arquitetura final, armazenamento, rede e
segurança, logs e monitoramento, estimativa de custos, evidências de desempenho e
procedimento de deploy e recuperação. "A banca vê o produto; a nota de Nuvem vê a
operação."

**Evidências:**

- URL no ar e diagrama final (AV6);
- deploy, republicação e rollback por tag (`docs/deploy/replit.md` e `docs/releases/`);
- RPO e RTO (`nuvem.md`, seção 7);
- os itens dos Incrementos 3 a 6.

**Lacunas:**

1. **O link precisa ficar no ar até 11/12.** O `nuvem.md` (seção 6) prevê decidir "depois
   da banca (01/12/2026)" entre manter ou desligar a publicação, mas a entrega de Nuvem
   (roteiro da Aula 13) pede a URL pública funcional até **11/12/2026**. **Ação:** registrar
   uma DL mantendo a publicação ao menos até 11/12. Desligar antes faria perder um item da
   nota.
2. **Falta uma arquitetura final única e coerente.** A produção é Replit (PaaS), sem banco,
   proxy ou VPC. Esses componentes aparecem nas Aulas 9, 11 e 12 como **laboratório** ou
   **proposta de evolução** (Incremento 4 da Aula 11). O PDF final precisa separar
   claramente o que está implantado do que é proposta. Sem isso, o avaliador pode procurar
   um PostgreSQL ou um NAT Gateway que não existem em produção.
3. **O RTO foi estimado, não medido** (30 a 60 min, DL-10). É aceitável com a justificativa
   registrada. Uma alternativa sem risco seria medir a recriação num segundo projeto
   Replit, sem apagar o atual.

## 3. Regras de incrementalidade (slide 12)

| Regra | Situação | Observação |
| --- | --- | --- |
| Repositório único | Atendida | Produto, documentação e atividades de Nuvem no mesmo repositório. As aulas vão para a `main` pelo PR #41 |
| Versões identificáveis | Parcial | O produto tem tags (`v1.0-beta`, `v1.0`, `av4-*`). Os incrementos de Nuvem ainda não. Sugestão: depois do merge do #41, uma tag ou uma tabela "incremento → commit" |
| Contribuição individual | A organizar | O slide diz "cada integrante **explica** uma parte". Isso combina com a metodologia da equipe: revisão em PR, não commit obrigatório por pessoa (relatório da Aula 13). Sugestão de divisão na seção 4 |
| Sem credenciais expostas | Atendida | Gitleaks limpo e barreira de pre-commit ativa (Aula 13) |
| Custos controlados | Quase atendida | Os laboratórios foram desligados ao fim de cada aula. Só o contêiner e o volume `radar-enem-pg` da Aula 9 ficaram guardados, parados, e podem ser removidos. Em produção, falta a decisão de manter até 11/12 (Incremento 7) |
| Documentação curta | Atenção | Os relatórios das aulas são extensos. Para o PDF final, cada incremento deve caber em 1 ou 2 páginas, com links para as evidências |
| "Se um incremento quebra o anterior, a solução ainda não é incremental" | Atendida | O rodapé com versão (Aula 7) não muda o Replit, o gancho (Aula 13) não toca o produto e as propostas de rede não alteraram a produção |

## 4. Plano de ação até a entrega de 11/12

| Prioridade | Ação | Incremento | Responsável sugerido (papéis do Plano e das DLs) |
| --- | --- | --- | --- |
| 1 | Registrar em DL a manutenção do link no ar até 11/12 | 7 | Samuel (PO, dono da conta do Replit) |
| 2 | Proteger a branch `main` (PR obrigatório, 1 aprovação, CI) | 4 | Conta admin do repositório |
| 3 | Escrever a ficha única do Incremento 1, com a revisão da estimativa da AV1 | 1 | Vinícius (responsável por Cloud no Plano), com revisão do PO |
| 4 | Anotar o custo real de novembro no painel de Billing | 5 e 7 | Samuel |
| 5 | Levar o alerta da Aula 13 à seção 7 do `nuvem.md` | 5 | Guilherme (QA e segurança) |
| 6 | Medir no Replit com 3 a 5 sessões simultâneas | 6 | Vinícius |
| 7 | Atualizar "Backup: Parcial" para atendido, citando a Aula 8 | 3 | Quem montar o PDF final |
| 8 | No PDF final, uma seção por incremento (1 a 2 páginas), separando implantado de proposta | 7 | Equipe, com um integrante apresentando cada bloco |

**Divisão sugerida da explicação por integrante** (regra "cada integrante explica uma
parte"), conforme os papéis registrados:

- **Samuel (PO):** Incrementos 2 e 7, porque conduziu a publicação no Replit.
- **Vinícius:** Incrementos 1, 3 e 6: responsável por Cloud no Plano, autor das atividades
  de Nuvem e do benchmark.
- **Guilherme:** Incrementos 4 e 5: QA, segurança e monitoramento.

## 5. Conclusão

O Radar ENEM já cumpre a regra do slide 3: está disponível, seguro e observável, com
evidência no repositório para cada um dos sete incrementos. O ponto fraco não é técnico, é
de apresentação. As respostas estão espalhadas, a estimativa de custo da AV1 ficou
desatualizada e falta separar, no documento final, o que roda em produção do que foi
laboratório ou proposta.

As três ações de maior peso cabem antes de 11/12 e não exigem nenhum recurso novo na nuvem:

- manter o link no ar;
- proteger a `main`;
- consolidar a ficha do Incremento 1.
