# Arquitetura final implantada, rede e pontos únicos de falha (itens 1, 8, 12 e 14)

Checklist Unificado de Computação em Nuvem: item 1 (segregação de rede e portas mínimas),
item 8 (pontos únicos de falha), item 12 (revisão arquitetural final, desempenho × custo)
e item 14 (diagrama final único, provedor, modelo de serviço, alternativas e riscos).
Situação em 30/11/2026, com a v1.0.1 (`c212a7f`) no ar.

![Ambiente implantado](arquitetura-final.png)

Fonte editável: [`arquitetura-final.svg`](arquitetura-final.svg). O diagrama mostra **só o que
está implantado**. O quadro tracejado lista o que foi laboratório ou proposta nas aulas e
**não** existe em produção: não há banco, proxy próprio, VPC, contêiner Docker nem
armazenamento de objetos no ambiente real.

## 1. Rede: camadas, fluxos e portas (item 1)

| Origem | Destino | Porta e protocolo | Camada | Situação |
| --- | --- | --- | --- | --- |
| Visitante | Proxy do Replit | **443** HTTPS e WebSocket seguro | Pública | Única porta pública |
| Visitante | Proxy do Replit | 80 HTTP | Pública | Responde 301 para o HTTPS |
| Proxy do Replit | App Streamlit na VM | 8501, interna | Privada | Sem acesso direto da internet |
| App | `data/analytics/*.parquet` | Leitura de arquivo local | Privada | Sem rede |
| GitHub Actions (monitor) | Proxy do Replit | 443, só GET | Pública | Health, página inicial e 25 sondagens dos artefatos |
| PO | Projeto no Replit | 443 (painel web) | Administração | Só o PO, único membro |

Não existe banco, cache nem SSH em produção, então nenhum desses serviços pode estar aberto
para `0.0.0.0/0`. O que o app oferece a mais do que a página (o endpoint `/_stcore/metrics`
e a falta dos cabeçalhos CSP e X-Frame-Options) é risco aceito, porque só se corrige com um
proxy próprio que o Replit não oferece (AV6 e Aula 13). Tabela completa em
`docs/av6/nuvem.md`, seção 4.

## 2. Provedor, modelo de serviço e alternativas (item 14)

| Decisão | Escolha | Por quê | Alternativas descartadas |
| --- | --- | --- | --- |
| Provedor | Replit (nuvem pública) | Aceita os artefatos **fora do Git** num projeto privado (R1, ADR-001); a assinatura Core do PO cobre o custo (DL-06 e DL-08) | Streamlit Community Cloud e Hugging Face Spaces: publicam a partir do repositório e exporiam os artefatos. Azure: configuração e custo acima do necessário para um app sem estado |
| Modelo de serviço | **PaaS** | O app é um processo sem estado que lê 12,6 MB de arquivos; não há sistema operacional para administrar | IaaS (VM com Docker, testada na Aula 5): mais controle, mas exige manter SO, TLS e atualizações. Serverless: o Streamlit precisa de conexão WebSocket longa e de cache em memória |
| Tipo de publicação | **Reserved VM compartilhada**, sempre ligada | Sem partida a frio: o cache dos artefatos fica carregado | Autoscale: mais barato com pouco acesso, mas a primeira visita pagaria a carga dos dados; VM dedicada: folga de memória por cerca de US$ 35 por mês |
| Região | South America | Mais perto dos usuários (participantes do ENEM) | — |

## 3. Pontos únicos de falha (item 8)

Os números são os círculos vermelhos do diagrama.

| # | Ponto único | Impacto se falhar | Mitigação atual | Mitigação possível | Custo × benefício |
| --- | --- | --- | --- | --- | --- |
| 1 | **VM única** | App fora do ar até reiniciar | Replit reinicia o processo; alertas de tempo de atividade por e-mail; monitor a cada 3 h; republicação em cerca de 3 min | Duas réplicas com balanceamento | Não compensa: app sem estado, acesso esporádico e acadêmico; dobraria o custo para ganhar minutos de disponibilidade |
| 2 | **Região única** | Indisponibilidade regional derruba o app | Nenhuma além do RTO de recriação (30 a 60 min) | Publicação em segunda região | Não compensa no escopo; risco baixo e sem dado do usuário a perder |
| 3 | **Conta única do PO no Replit** | Perda da conta ou fim da assinatura derruba a operação | Código e passo a passo de recriação no GitHub (`docs/deploy/replit.md`); senha exclusiva | Segundo administrador ou conta institucional | Baixo custo, alto benefício: recomendado se o projeto continuar depois da avaliação |
| 4 | **Artefatos num só projeto** | Arquivo corrompido ou apagado quebra as consultas | Cópia de referência no computador do PO, hash SHA-256 conferido antes de cada publicação, restauração testada (Aula 8) | Armazenamento de objetos com versionamento | Não compensa hoje: os artefatos mudam no máximo uma vez por edição do ENEM |
| 5 | **Monitor externo a cada 3 h**, sujeito a atrasos do GitHub | Queda percebida com atraso | Alertas nativos do Replit (e-mail) cobrem o intervalo | Checagem de 30 s num serviço externo | Os alertas do Replit já fecham a lacuna sem custo |
| 6 | **Memória perto do limite** (cerca de 1,9 GiB de 2 GiB) | Reinício por falta de memória (OOM) com tráfego atípico | Uso estável e sem crescimento; gatilho de ação na DL-12 | Compactar os artefatos em memória (v1.1) ou VM dedicada | Compactar custa só desenvolvimento; a VM dedicada mais que dobra o custo |

## 4. Revisão arquitetural final: desempenho × custo (item 12)

A melhoria escolhida (cache dos artefatos sem cópia, `st.cache_resource`, PR #39) atendeu
o objetivo **sem mudar de máquina nem de custo**: do clique até o resultado, a consulta
representativa (Recorte territorial) caiu de 1,82 s para 1,01 s (−45%), e a página inicial,
de 0,51 s para 0,34 s (−34%), na mesma VM de cerca de US$ 15 por mês
(`docs/deploy/replit.md`, antes × depois). A alternativa de força, a VM dedicada de cerca
de US$ 35 por mês, não foi necessária.

O custo da melhoria apareceu na memória: o cache compartilhado ocupa cerca de 1,9 GiB dos
2 GiB, contra 838 MiB na beta. A arquitetura continua adequada para o uso atual, com uma
ressalva registrada (DL-12): a próxima evolução não é escalar a máquina, e sim compactar a
representação dos dados em memória. A arquitetura final fica:

- **mantida:** PaaS, Reserved VM compartilhada, região South America, artefatos agregados
  fora do Git, monitor externo e alertas nativos;
- **evolução v1.1:** artefatos compactos em memória, medição de memória antes e depois, e o
  script de medição esperando os gráficos desenhados;
- **descartado por custo × benefício:** réplicas, segunda região, VM dedicada e
  armazenamento de objetos.

## 5. Riscos

| Risco | Probabilidade | Impacto | Tratamento |
| --- | --- | --- | --- |
| Falta de memória | Média, com tráfego atípico | App reinicia (minutos fora) | DL-12 |
| Dependência da conta pessoal do PO | Baixa até a avaliação | Alto | SPOF 3 |
| Exposição de artefatos | Baixa | Alto (ADR-001) | Monitor com 25 sondagens; artefatos fora do Git e do servidor de estáticos |
| Custo inesperado | Baixa | Baixo a médio | `custos.md`, seção 3 |
| Primeira visita lenta | Alta em rede fraca | Médio | Front-end do Streamlit sem compressão (cerca de 9 MB na primeira visita); avaliar na v1.1 |
