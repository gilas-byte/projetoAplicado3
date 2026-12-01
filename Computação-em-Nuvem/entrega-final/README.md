# Entrega final de Computação em Nuvem: mapa de evidências

Checklist Unificado de Entrega Final (Prof. Felipe Sovernigo, publicado em 26/11/2026;
entrega em PDF único até 11/12/2026). Esta pasta reúne o que faltava consolidar, e a tabela
abaixo liga cada item do checklist à evidência no repositório. Contexto completo na issue
#43.

- **Repositório:** <https://github.com/gilas-byte/projetoAplicado3>
- **URL pública:** <https://radarenem-projetoaplicado3-kirasapiens.replit.app>
- **Health check:** <https://radarenem-projetoaplicado3-kirasapiens.replit.app/_stcore/health>
- **Versão no ar:** `v1.0.1` (`c212a7f`), publicada em 30/11/2026

| # | Item | Situação | Evidência |
| --- | --- | --- | --- |
| 1 | Segregação de rede e portas mínimas | Atendido | [`arquitetura-final.md`](arquitetura-final.md), seção 1 e diagrama; `RUNBOOK.md`, seção 5 |
| 2 | Isolamento de dados | Atendido | Artefatos fora do Git (`.gitignore`) e do servidor de estáticos (DL-09); monitor com 25 sondagens (Actions); projeto com um único membro (print 12) |
| 3 | Zero credenciais | Atendido, com resíduo documentado | [`seguranca-credenciais.md`](seguranca-credenciais.md); [`evidencias/`](evidencias/) |
| 4 | IAM e plano de correção | Atendido | [`iam.md`](iam.md) |
| 5 | Logs, métricas e falha | Atendido | `RUNBOOK.md`, seção 7; prints 04 a 06; incidente simulado (Aula 13); requisições de sucesso e de erro da produção ([`evidencias/04-requisicoes-producao.txt`](evidencias/04-requisicoes-producao.txt)) e saída do monitor ([`evidencias/05-monitor-producao-2026-11-30.json`](evidencias/05-monitor-producao-2026-11-30.json)) |
| 6 | Alerta operacional | Atendido | `RUNBOOK.md`, seção 8; alertas do Replit ligados (print 02); monitor externo |
| 7 | Custos, riscos e contenção | Atendido | [`custos.md`](custos.md) e [`custos.tsv`](custos.tsv); prints 07 a 11 |
| 8 | Pontos únicos de falha | Atendido | [`arquitetura-final.md`](arquitetura-final.md), seção 3 |
| 9 | Consulta representativa | Atendido | `docs/deploy/replit.md` (Recorte territorial, Matemática, 2022, nota 650, SC) |
| 10 | Linha de base com 3+ execuções | Atendido | `docs/deploy/medicoes/producao-antes-2026-11-29.json` (5 execuções) |
| 11 | Melhoria técnica concreta | Atendido | `st.cache_resource` sem cópia (PR #39, `app/ui.py`, `congelar`) |
| 12 | Antes × depois e revisão arquitetural | Atendido | `docs/deploy/replit.md`; [`arquitetura-final.md`](arquitetura-final.md), seção 4; DL-12 |
| 13 | URL, captura de ponta a ponta e deploy | Atendido | Prints 13 a 16; `docs/deploy/replit.md`; `RUNBOOK.md`, seções 3 e 10 |
| 14 | Diagrama final, provedor e modelo de serviço | Atendido | [`arquitetura-final.md`](arquitetura-final.md), seção 2 e diagrama |
| 15 | Camadas de dados | Atendido | `docs/av6/nuvem.md`, seção 5; relatório da AV6, cap. 3; diagrama da camada de dados ([`diagrama-dados.svg`](diagrama-dados.svg)) |
| 16 | `RUNBOOK.md` | Atendido | [`RUNBOOK.md`](../../RUNBOOK.md) |
| 17 | Backup e recuperação | Atendido | `RUNBOOK.md`, seções 9 e 11; restauração da Aula 8 |
| 18 | Limpeza de recursos | Atendido | [`limpeza.md`](limpeza.md); [`evidencias/03-limpeza-laboratorios.txt`](evidencias/03-limpeza-laboratorios.txt) |
| — | Contribuição individual e versões | Atendido | [`contribuicao-e-versoes.md`](contribuicao-e-versoes.md) |

**PDF único da entrega:** [`relatorio-nuvem.md`](relatorio-nuvem.md) reúne os 18 itens na ordem do
checklist, com os prints e diagramas embutidos, e vira `entrega-final-nuvem.pdf` com
`python Computação-em-Nuvem/entrega-final/gerar_pdf.py` (requer `markdown-it-py`,
`playwright` e `pypdf>=6`, testado com o 6.17 e o 7.2). A aparência segue a identidade visual do pitch do Projeto Aplicado
(navy, ciano, Poppins e Inter) e o cabeçalho do modelo de relatório técnico do SENAI/SC; os
logotipos e as fontes (licença SIL OFL, arquivos `OFL-*.txt`) ficam em
[`identidade/`](identidade/).

Os prints citados estão em `docs/deploy/evidencias/painel-2026-11-30/`, com a descrição de
cada um no README da pasta.
