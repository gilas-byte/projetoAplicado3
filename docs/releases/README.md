# Releases do Radar ENEM

Cada entrega avaliada recebe uma tag no GitHub apontando para o commit da `main` que
foi entregue, com estas notas. As tags das AVs anteriores à AV4 não foram criadas na
época (pendência registrada no relatório da AV3, seção 6.6); as da AV4 são
`av4-equidade-samuel`, `av4-territorial-vinicius` e `av4-capital-gilas`, uma por
capítulo autoral.

## v1.0-beta (AV6, publicação beta no Replit)

- **Tag:** `v1.0-beta`, criada na `main` depois do merge do PR das atualizações da AV6
  (deploy, estatística, engenharia e front, num único PR).
- **Link público:** registrado em `docs/deploy/replit.md` e na DL-08.
- **Artefatos publicados:** os cinco da execução de referência, com os hashes de
  `docs/deploy/artefatos.sha256`, conferidos por `scripts/auditar_artefatos.py`.

**Novidades em relação à AV4**
- Publicação no Replit como hospedagem definitiva (DL-08), com auditoria dos artefatos
  antes de publicar e checagem de saúde e de exposição depois.
- Quartis e caixa protegida (boxplot com bigodes em P5/P95) na página inicial.
- Cores com contraste acessível nos dois temas, gráfico de medianas das UFs em pontos e
  rodapé com fonte e versão dos dados.
- Análises com dados reais para o relatório: drift entre edições, Z-Score contra a
  normal e amostragem (`docs/av6/estatistica.md`).
- Manifesto da TRUSTED com `run_id`, commit e duração.

**Riscos conhecidos**
- Memória: pico de cerca de 1,2 GB com as quatro páginas no mesmo processo, medido no
  ambiente de desenvolvimento; a VM compartilhada tem 2 GB. Na beta, a publicação usou no
  pico cerca de 838 MiB (41%).
- Revisão de QA do ADR-001 pendente (concluída em 24/11/2026, DL-10).
- Teste de usabilidade com o público-alvo em andamento (`docs/qa/teste-usabilidade.md`).
  Situação superada: o teste não foi realizado (ver os riscos da v1.0).

**Como voltar** (rollback): republicar o commit da tag anterior, conforme
`docs/deploy/replit.md`.

## v1.0 (AV6, entrega final)

- **Tag:** `v1.0`, criada em 24/11/2026 no commit `48a32cd` (merge do PR #39, pente fino,
  DL-10). Ela marca a versão do produto descrita no relatório da AV6 (PR #40).
- **Publicação:** a republicação de 24/11/2026 foi a do PR #38, anterior ao pente fino. O
  pente fino entrou no ar na republicação de 30/11/2026, feita a partir da `main`
  (`c93ba9b`) depois da medição de linha de base pelo navegador (PR #45,
  `docs/deploy/medicoes/`). O registro dessa republicação e a medição do depois estão em
  `docs/deploy/replit.md` (PR #49).
- **Link público:** o mesmo da beta, registrado no README.
- **Artefatos publicados:** os mesmos cinco da beta, conferidos por
  `scripts/auditar_artefatos.py` antes de cada publicação.

**Novidades em relação à beta**
- Identidade visual (PR #38): logotipos do Radar ENEM e da KiraSapiens Neurotech e bordas
  e arcos em azul neon nos dois temas.
- Dependências indiretas fixadas para a verificação de segurança do Replit (PR #36).
- Artefatos em cache sem cópia: a página territorial executa em 23 ms, e não mais 611 ms
  (1 CPU).
- Legenda dos percentis com a mesma definição em todas as páginas.
- CI com linter (ruff) e auditoria de vulnerabilidades (pip-audit).
- Revisão de QA do ADR-001 concluída.

**Riscos conhecidos**
- Teste de usabilidade com o público-alvo não feito (`docs/qa/relatorio-qa-av6.md`, seção 6).
- RTO não medido; a republicação leva cerca de 3 min.
- O Streamlit não permite configurar CSP nem X-Frame-Options.

**Como voltar** (rollback): republicar o commit da tag `v1.0-beta`, conforme
`docs/deploy/replit.md`.

## v1.0.1 (correções depois da AV6)

- **Tag:** `v1.0.1`, criada em 30/11/2026 no commit `c212a7f` (merge do PR #46), com as
  Releases [v1.0](https://github.com/gilas-byte/projetoAplicado3/releases/tag/v1.0) e
  [v1.0.1](https://github.com/gilas-byte/projetoAplicado3/releases/tag/v1.0.1) no GitHub,
  sem nenhum arquivo de dados anexado.
- **Publicação:** em 30/11/2026, das 09:53 às 09:56 (build `ae45ab86`), conferida por
  `checar_saude.py` e pelo monitor (`docs/deploy/replit.md`).
- **Link público:** o mesmo da v1.0. Os artefatos não mudam (mesmos cinco arquivos e hashes).
- **Origem:** auditoria externa do repositório feita depois da entrega da AV6 (issue #43,
  tarefa C). Nenhuma mudança de arquitetura.

**Correções**
- Monitor externo (`scripts/checar_saude.py`): o código de saída passa a considerar a
  página inicial, e não só o endpoint de saúde; uma sondagem de privacidade sem resposta, ou
  com um status que não é recusa definitiva do caminho (5xx, 429, 408...), passa a ser
  "inconclusiva" e falha, em vez de valer como "nada exposto"; as sondagens usam o mesmo
  User-Agent da checagem de saúde. O workflow agendado usa tempo-limite de 10 s por
  requisição, para caber nos 10 minutos do job. Testes novos com a rede simulada
  (`tests/test_checar_saude.py`).
- Página inicial: média, mediana, desvio-padrão e Z-Score de cada área na visão técnica,
  como nos módulos (RF02). As medidas não dependem da nota digitada e ficam em cache por
  processo.
- Página inicial: a nota digitada passa pelas mesmas regras dos módulos (de 0 a 1000, uma
  casa decimal nas objetivas, redação múltipla de 20), com a função compartilhada
  `validar_nota` em `scripts/estatistica.py`.
- Percentil: a frase da visão simples, o eixo e a série do gráfico dizem que quem tirou a
  mesma nota conta pela metade (posto médio, DL-01). O destaque da página inicial usa
  vírgula decimal ("acima de 81,4%"), como o resto do app.
- Auditoria de artefatos (`scripts/auditar_artefatos.py`): rejeita arquivo sem linhas,
  valores nulos e notas não finitas; no modo `--estrito`, falha também quando falta o hash
  de referência de um artefato; um arquivo corrompido vira falha no relatório, sem
  interromper a auditoria.
- Busca do percentil (`scripts/estatistica.py`): `bisect_left` direto na distribuição
  (`key=`), sem montar a lista das notas a cada consulta. A consulta passa a ser O(log k)
  de fato.

**Riscos conhecidos**
- Os mesmos da v1.0.
- O monitor fica mais rigoroso: uma instabilidade de rede na sondagem de privacidade agora
  gera falha (e e-mail do GitHub) em vez de passar em silêncio.
- Memória da publicação em cerca de 92% dos 2 GiB com todas as páginas carregadas
  (30/11/2026), efeito do cache sem cópia da v1.0. Decisão e gatilho na DL-12; correção
  prevista para a v1.1.

**Como voltar** (rollback): republicar o commit da tag `v1.0`, conforme
`docs/deploy/replit.md`.

## Encerramento (14/12/2026)

Sem versão nova: a última versão publicada foi a **v1.0.1**. A publicação no Replit foi
parada no encerramento acadêmico do projeto (DL-13), e a v1.1 prevista na DL-12 não será
feita. Entregas, notas e lições em [`docs/encerramento.md`](../encerramento.md).
