# Contribuição individual e versões por incremento

Conferência final do Checklist Unificado de Computação em Nuvem: "repositório único com
versões identificáveis por incremento" e "tabela de contribuição individual com camada e
commits de cada integrante". Dados do histórico real do GitHub em 30/11/2026 (branch `main`,
commits sem merge; PRs integrados de #1 a #50; o #51, que traz o PDF, não entra na contagem).

## 1. Contribuição individual

| Integrante | Papel | Camada sob responsabilidade em Nuvem | Commits na `main` | PRs integrados (autor) | Aprovações dadas | Evidências principais |
| --- | --- | --- | --- | --- | --- | --- |
| Samuel Silva de Rezende (`kiraabin`) | Product Owner | Hospedagem e operação no Replit: publicação, republicações, monitor externo, custos, painel, IAM da conta, decisões (DL-06, DL-08, DL-10 a DL-12) | 102 | 20 | 14 | PRs #33, #35, #36, #37 (publicação beta), #39 (cache sem cópia e monitor), #46 (v1.0.1) e #50 (entrega final); prints do painel |
| Vinícius Joacir dos Anjos (`vini20041994`) | Desenvolvedor e responsável por Cloud no Plano de Trabalho | Camadas de dados (RAW → TRUSTED → ANALYTICS, PRs #3 a #5), laboratórios das Aulas 3 a 13 aplicados ao Radar ENEM, medições de desempenho em produção, runbook, versões | 44 | 17 | 19 | PRs #3, #4 e #5 (fundação de dados, ETL e ANALYTICS), #44 (Aulas 3 a 13 e análise dos incrementos), #45 (medição antes), #48 (`RUNBOOK.md`), #49 (medição depois); tag `v1.0.1` e Releases |
| Guilherme da Silva Anselmo (`gilas-byte`) | QA e front; dono do repositório | Front e servidor de estáticos (DL-09), configuração do repositório e proteção da `main` | 31 | 7 | 2 | PR #30 (front), DL-09, ruleset `proteger-main` (issue #47) |

Os commits somam os nomes de autor usados por cada integrante (por exemplo, `Samuel Silva de
Rezende` e `kiraabin`). A metodologia da equipe é revisão em PR, não commit obrigatório por
pessoa (Plano de Trabalho e Aula 13): toda mudança na `main` passou por PR revisado por
outro integrante. A tabela de contribuição do PDF traz a camada e os commits de cada
integrante, com links diretos.

Lista de commits de cada integrante no GitHub:
[Samuel](https://github.com/gilas-byte/projetoAplicado3/commits?author=kiraabin),
[Vinícius](https://github.com/gilas-byte/projetoAplicado3/commits?author=vini20041994) e
[Guilherme](https://github.com/gilas-byte/projetoAplicado3/commits?author=gilas-byte).

## 2. Versões identificáveis por incremento

| Incremento | Tema | Versão ou PR | Data | Evidência |
| --- | --- | --- | --- | --- |
| 1 | Arquitetura e custos | DL-06 (PR #16); `docs/av6/nuvem.md` (PR #33); Aula 4 (PR #44); `arquitetura-final.md` e `custos.md` (PR da entrega final) | 08/11 a 30/11/2026 | Diagrama, alternativas, custo real |
| 2 | Implantação inicial | Tag **`v1.0-beta`** (`eb695db`, PR #37) | 19/11/2026 | URL pública, `docs/deploy/replit.md` |
| 3 | Armazenamento e dados | `nuvem.md`, seção 5 (PR #33); Aula 8 (PR #44); `RUNBOOK.md`, seção 11 (PR #48) | 16/11 a 30/11/2026 | Camadas, volumetria, backup testado |
| 4 | Redes e segurança | DL-09 (PR #33); Aulas 11 a 13 (PR #44); ruleset (issue #47); `seguranca-credenciais.md` e `iam.md` (PR da entrega final) | 16/11 a 30/11/2026 | Portas, gitleaks, matriz IAM |
| 5 | Monitoramento e custos | Monitor externo (PR #39, tag **`v1.0`**); monitor com três estados (PR #46, tag **`v1.0.1`**); `RUNBOOK.md` (PR #48); painel e custo real (PR da entrega final) | 24/11 a 30/11/2026 | Actions, alertas do Replit, Billing |
| 6 | Desempenho e cache | Cache sem cópia (PR #39, tag **`v1.0`**); antes (PR #45); depois (PR #49) | 24/11 a 30/11/2026 | Antes × depois no link público |
| 7 | Produção e defesa | Tag **`v1.0.1`** (`c212a7f`, no ar desde 30/11/2026); DL-11 e DL-12 e esta pasta (PR da entrega final) | 30/11/2026 | URL, runbook, PDF final |

As tags marcam versões do **produto**; os incrementos de Nuvem se identificam pelos PRs, que
ficam no histórico do GitHub com revisão, CI e data.
