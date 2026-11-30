# Credenciais e o incidente das senhas de laboratório (item 3 e regra eliminatória)

Checklist Unificado de Computação em Nuvem, item 3 ("zero credenciais no repositório") e
regra eliminatória ("qualquer senha, token, chave de API ou credencial exposta no código-fonte
ou no histórico do repositório GitHub configura falha crítica"). Conferência de 30/11/2026.

## 1. Situação do repositório

| Verificação | Resultado | Evidência |
| --- | --- | --- |
| gitleaks em todo o histórico das 37 branches e 6 tags (150 commits), com as regras padrão e uma regra extra para atribuição de senha | 12 achados, **todos falsos positivos** (senha propositalmente errada, variável do psql, impressão digital pública de chave GPG, chave de exemplo da AWS) | [`evidencias/01-gitleaks-historico.txt`](evidencias/01-gitleaks-historico.txt) |
| Valor exato das três senhas de laboratório em todas as branches e tags | **0 ocorrências** | [`evidencias/02-varredura-senhas-laboratorio.txt`](evidencias/02-varredura-senhas-laboratorio.txt) |
| Padrões de chave do GitHub, da OpenAI, da AWS e de chave privada | 0 credenciais reais (só a chave de exemplo da AWS, de propósito, no teste da Aula 13) | idem |
| `.env`, `.env.*` e `.streamlit/secrets.toml` no `.gitignore`; nenhum desses arquivos versionado | Atendido | `.gitignore` (linhas 5, 6 e 8); `.env.example` só com nomes |
| Segredos do app em produção | **Nenhum**: o código não lê senha, token nem chave; as únicas variáveis são caminhos de arquivos (`RADAR_DIST_*`) | `RUNBOOK.md`, seção 3; `.env.example` |
| Barreira para segredos novos | Gancho de pre-commit com gitleaks (Aula 13) | `Computação-em-Nuvem/aula13-blindagem/pre-commit` |

A regra extra (`gitleaks-radar.toml`) existe porque as regras padrão do gitleaks **não**
reconheceram as senhas de laboratório no PR #41: a auditoria da Aula 13 passou limpa com
elas no histórico. Desde 30/11/2026, a varredura usa as duas.

## 2. Incidente: senhas de laboratório no PR #41

| Campo | Registro |
| --- | --- |
| **O que vazou** | Três senhas de laboratório Docker local, copiadas dos roteiros das Aulas 9 e 11: a do usuário `radar` e a do papel só de leitura do PostgreSQL de teste, e a de um `exemplo.env` da rede em camadas |
| **Onde** | Commits do PR #41 (atividades das Aulas 3 a 13), aberto em 29/11/2026 e **nunca integrado** à `main`; o PR #42 foi aberto sobre a mesma branch |
| **Impacto** | Nenhum serviço real. As senhas só valiam para contêineres locais e descartáveis. O Radar ENEM publicado não tem banco, login nem senha |
| **Detecção** | 29/11/2026, na revisão do PR #41 pelo PO (busca por `PASSWORD`), antes do merge |
| **Correção** | O conteúdo foi refeito numa branch limpa, com as senhas lidas de variáveis de ambiente (PR #44, integrado em 29/11/2026). Os PRs #41 e #42 foram fechados e as branches antigas apagadas |
| **Invalidação** | Os valores não autenticam nada fora dos laboratórios locais e descartáveis; os scripts novos exigem a senha no ambiente, e o volume parado da Aula 9 entra na limpeza de recursos (`limpeza.md`) |
| **Resíduo** | O GitHub mantém uma referência interna de todo PR, inclusive dos fechados (`refs/pull/41/head` e `refs/pull/42/head`). Elas ainda apontam para os commits antigos, e a aba "Files changed" desses PRs mostra os valores. Nenhum integrante consegue apagar essas referências: só o GitHub Support, e só quando a troca da credencial não basta para mitigar o risco. Como as senhas já não valem em lugar nenhum, a mitigação adotada é a invalidação |
| **Prevenção** | (1) a `main` exige PR, 1 aprovação e CI (ruleset `proteger-main`, issue #47), então nada entra sem revisão; (2) a varredura com a regra de senha roda antes de cada entrega; (3) roteiros de laboratório passam a usar `${VARIAVEL}` em vez do valor literal |

O registro é feito de forma transparente de propósito: quem abrir o PR #41 encontra o
incidente já documentado, com causa, impacto, correção e prevenção.
