# IAM: matriz de permissões da produção e plano de correção (item 4)

Checklist Unificado de Computação em Nuvem, item 4: quem acessa o quê, com que papel e por
quê, mais o plano de correção das pendências (EaD 4). Conferência de 30/11/2026. A matriz da
Aula 13 (`Computação-em-Nuvem/aula13-blindagem/`) é do **laboratório**; esta é a da
**produção**.

## 1. Matriz de permissões

| Recurso | Quem | Papel | Pode | Por quê | Evidência |
| --- | --- | --- | --- | --- | --- |
| Repositório GitHub `gilas-byte/projetoAplicado3` (público) | Guilherme (`gilas-byte`) | Dono (admin) | Tudo, inclusive configurar o repositório e o ruleset | Criou o repositório (conta pessoal) | Configurações do repositório |
| | Samuel (`kiraabin`) e Vinícius (`vini20041994`) | Colaboradores com escrita | Criar branches e PRs, revisar e integrar **por PR** | Desenvolvem e revisam o produto | Histórico de PRs. A conta do PO no GitHub usa autenticação em dois fatores, com aplicativo autenticador (print 19) |
| | Qualquer pessoa | Leitura | Ler o código e a documentação | Repositório público da disciplina | — |
| Branch `main` | Todos, **inclusive o dono** | — | Mudar só por PR com 1 aprovação e o check `testes` verde; ninguém apaga nem força push. Bypass: nenhum | Revisão em par e CI obrigatórios (Plano de Trabalho) | Ruleset `proteger-main` (issue #47) |
| GitHub Actions | Workflows `qualidade.yml` e `monitor-producao.yml` | Token do workflow | `contents: read` no monitor; nenhum segredo configurado | O monitor só faz GET no link público | `.github/workflows/monitor-producao.yml` |
| Conta e projeto no Replit | Samuel (PO) | **Único membro**, administrador do espaço de trabalho "Projeto Aplicado 3 - Radar Enem" | Publicar, republicar, ver logs, métricas e custo | Dono da assinatura Core que paga a VM (DL-06 e DL-08) | Print 12 do painel. Login por e-mail institucional e senha, sem segundo fator (seção 2) |
| | Demais pessoas | Nenhum acesso | — | Menor privilégio: ninguém mais precisa publicar | Print 12 (nenhum convidado) |
| | Agent do Replit | Assistente dentro do projeto | Só o que o PO pede em prompt fechado; sem alterar código do produto, sem push | Configurar e conferir a publicação (DL-08, item 4) | `docs/deploy/prompt-agente-*.md` |
| App publicado | Qualquer pessoa na internet | Visitante anônimo | Usar o app pelo HTTPS. Nada é gravado (R6) | Produto público, sem login | Print 01 (compartilhamento público) |
| Artefatos da ANALYTICS (`data/analytics/`, 5 Parquet) | Processo do app na VM | Leitura local | Ler os arquivos | Única fonte das consultas | `RUNBOOK.md`, seção 1 |
| | Visitante | **Nenhum** | Não consegue baixar: o monitor sonda 25 caminhos a cada execução | ADR-001 (a distribuição exata nunca sai do backend) | `scripts/checar_saude.py`; Actions |
| | Samuel (PO) | Cópia de referência | Reenviar e republicar (backup) | Recuperação (`RUNBOOK.md`, seção 11) | `docs/deploy/artefatos.sha256` |
| RAW e TRUSTED (microdados, 7,5 GB e 374 MB) | Equipe, no computador de cada um | Local | Rodar o ETL | Reprodutíveis a partir do INEP, com hash | `data/raw/hashes.sha256` |
| Billing do Replit | Samuel (PO) | Dono da conta | Ver uso, pagar o plano, ligar recarga | Conta pessoal | Prints 07 a 11 |

## 2. Plano de correção

| Pendência | Risco | Ação | Situação |
| --- | --- | --- | --- |
| `main` sem proteção (apontada na Aula 13) | Commit direto sem revisão ou sem CI | Ruleset `proteger-main`: PR com 1 aprovação, check `testes`, sem exclusão nem force push, sem bypass | **Resolvida** em 30/11/2026 (issue #47) |
| Senhas de laboratório no histórico do PR #41 | Regra eliminatória | Branch limpa (PR #44), varredura com regra de senha | **Resolvida**; resíduo nos PRs fechados documentado em `seguranca-credenciais.md` |
| Conta do Replit com um único administrador e sem segundo fator | Ponto único de falha de acesso: quem obtiver a senha (ou o acesso ao e-mail de login) controla a publicação; perder a conta derruba a operação | Os controles avançados de autenticação do Replit (SSO SAML, provisionamento de membros e logs de auditoria) exigem o plano Enterprise (prints 17 e 18), fora do alcance de um projeto acadêmico. Mitigação: senha exclusiva no Replit; a conta do GitHub do PO, que guarda o código e a proteção da `main`, usa dois fatores com aplicativo autenticador (print 19); nenhum dado de usuário fica no Replit (R6); o código e o passo a passo de recriação estão no GitHub (`docs/deploy/replit.md`), e outra conta consegue republicar em 30 a 60 min (RTO estimado) | **Risco aceito pelo PO**, com mitigação. Melhoria recomendada e de custo zero: segundo fator na conta de e-mail usada no login do Replit, que é o caminho de recuperação da senha |
| Repositório na conta pessoal de um integrante | Só o dono altera configurações do repositório | Ruleset sem bypass vale também para o dono; mudanças de configuração pedidas por issue | **Aceita** |
| `/_stcore/metrics` exposto e sem cabeçalhos CSP e X-Frame-Options | Vazamento de contadores agregados; clickjacking | Só corrigível com proxy próprio, que o Replit não oferece | **Risco aceito** (AV6 e Aula 13) |
