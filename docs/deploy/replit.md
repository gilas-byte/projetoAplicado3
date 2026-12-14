# Publicação no Replit

Responsável: Samuel Silva de Rezende (PO). Decisão em
[`docs/decisoes/README.md`](../decisoes/README.md#dl-08--replit-como-hospedagem-definitiva-e-publicação-beta) (DL-06 e DL-08).
A configuração está em [`.replit`](../../.replit). Modelo de serviço, segurança, custo e
operação em [`docs/av6/nuvem.md`](../av6/nuvem.md).

## O que precisa estar pronto

- Conta do Replit com plano Core (créditos mensais pagam a publicação).
- Os **cinco** artefatos da camada ANALYTICS, gerados pelo pipeline com os microdados
  reais. Eles **não** estão no GitHub (`.gitignore`, `docs/privacidade.md` R1). Os hashes
  de referência estão em [`artefatos.sha256`](artefatos.sha256).

  | Arquivo | Gerado por | Tamanho | Usado pela página |
  | --- | --- | --- | --- |
  | `dist_notas.parquet` | `scripts/etl.py` | 0,26 MB | Início (histograma) |
  | `dist_exata.parquet` | `scripts/etl.py` | 0,40 MB | Início (percentil exato) |
  | `dist_equidade.parquet` | `scripts/equidade.py` | 1,93 MB | Equidade socioeconômica |
  | `dist_territorial.parquet` | `scripts/territorial.py` | 7,96 MB | Recorte territorial |
  | `dist_capital.parquet` | `scripts/capital_escolar.py` | 2,08 MB | Capital escolar familiar |

## Passo a passo

1. **Criar o projeto a partir do GitHub.** No Replit: *Create App* → *Import from
   GitHub* → `https://github.com/gilas-byte/projetoAplicado3`. O Replit lê o `.replit`
   do repositório.
2. **Deixar o projeto privado.** Nas configurações do projeto, marcar como privado.
   Os artefatos têm frequências por nota e só podem ficar no backend (ADR-001); num
   projeto público qualquer visitante veria os arquivos.
3. **Enviar os artefatos.** No painel de arquivos, criar a pasta `data/analytics/` e
   arrastar para ela os cinco `.parquet`. Como `data/` está no `.gitignore`, eles
   nunca entram num commit feito pelo Replit.
4. **Conferir os artefatos (barreira de qualidade).** No *Shell* do projeto:

   ```
   pip install -q -r requirements.txt
   python scripts/auditar_artefatos.py
   ```

   Só seguir se terminar com `OK`. A auditoria confere colunas, chave do grão, piso de
   100 por grupo, coerência das CDFs, o total do Brasil entre artefatos e o SHA-256
   contra a referência. Ela grava `data/analytics/_manifesto_publicacao.json`, que o
   rodapé do app usa para mostrar a data e o commit dos dados.
5. **Testar no editor.** Clicar em *Run*. Conferir as quatro páginas: Início, Equidade,
   Recorte territorial e Capital escolar familiar.
6. **Publicar.** *Publish* → **Reserved VM**, máquina compartilhada (0,5 vCPU, 2 GB),
   sempre ligada (justificativa em `docs/av6/nuvem.md`, seção 1). Se o diálogo oferecer
   **Enable app monitoring**, ativar.
7. **Aquecer o app depois de cada publicação.** Abrir uma vez as quatro páginas. A
   primeira abertura do territorial carrega 2,2 milhões de linhas; depois os dados ficam
   em memória.
8. **Conferir saúde e privacidade pela rede.** De qualquer computador com o repositório:

   ```
   python scripts/checar_saude.py https://<app>.replit.app --vezes 20 --gravar
   ```

   Termina com erro se o app não responder ou se algum artefato puder ser baixado.
9. **Medir no ambiente real.** No *Shell* do Replit:

   ```
   python scripts/medir_desempenho.py --ambiente replit
   ```

   Commitar os dois JSON de `docs/deploy/medicoes/` e preencher a tabela abaixo.
10. **Registrar o link** público (`*.replit.app`) no README, na DL-06 e no relatório final.

## Dependências e filtro de pacotes do Replit

O Replit instala os pacotes por um filtro (Package Firewall, da Socket) que recusa com
erro 403 versões com vulnerabilidade conhecida. Em 18/11/2026 ele recusou o Pillow 12.3.0
e o 12.2.0, que o Streamlit 1.64 exigia (`pillow<13`): o CVE-2026-112900 (crítico, CVSS
9,2) e outras falhas afetam todas as versões anteriores à 13.0.0. Por isso o
`requirements.txt` passou para o Streamlit 1.66.1, o primeiro que aceita `pillow<14`, e
fixa `pillow==13.0.0`. O app não importa o Pillow diretamente; ele vem com o Streamlit.

Na primeira publicação, a verificação de segurança da tela Publish (que bloqueia
vulnerabilidades críticas) acusou anyio 4.9.0, certifi 2026.7.22, h11 0.9.0 e idna 3.9.0,
embora o pip tivesse instalado anyio 4.16.0, certifi 2026.10.23, h11 0.16.0 e idna 3.20.
A verificação lê os manifestos (`requirements.txt` e `requirements-benchmark.txt`) e
supõe versões para as dependências indiretas que não estão fixadas. Por isso o
`requirements.txt` também fixa essas quatro, nas versões instaladas e testadas, e o
`requirements-benchmark.txt` (que o app não instala) fixa `setuptools==84.2.1`, que zerou
os alertas altos e médios que vinham dele.

Se uma instalação no Replit voltar com 403, não contorne o filtro (por exemplo, trocando o
índice de pacotes): ache a versão corrigida, teste com a suíte inteira (305 testes na v1.0.1) e atualize o
`requirements.txt` por PR.

## Atualizar o app

- **Código:** a `main` do Replit tem de ficar igual à do GitHub, sem commits próprios. O
  procedimento usado em 24/11/2026 (PR #38), pelo agente com o prompt de
  [`prompt-agente-republicar.md`](prompt-agente-republicar.md), foi: guardar os commits locais
  numa branch de backup, `git fetch origin` e `git reset --hard origin/main` (o Replit exige
  autorizar esses comandos com `DANGEROUSLY_ALLOW_GIT=1`), auditoria, testes, **parar e
  iniciar de novo o Run** (o Streamlit não recarrega o `app/ui.py` já importado) e publicar.
  Nunca fazer push nem "Sincronizar alterações" pelo Replit: o GitHub só recebe mudanças
  por PR. Se o agente usar Node.js (automação de navegador), o Replit acrescenta
  `nodejs-24` ao `.replit`; essa mudança é descartada pelo painel Git antes de publicar.
- **Dados:** gerar os artefatos com o pipeline, substituir os arquivos em
  `data/analytics/`, atualizar `artefatos.sha256` por PR, rodar a auditoria e publicar de novo.
- **Voltar uma versão (rollback):** no *Shell*, `git checkout <commit anterior>`, auditoria e
  publicar. O commit em produção aparece no rodapé do app.

Atenção: a publicação é uma cópia do projeto no momento em que se clica em *Publish*.
Arquivos gravados pelo app durante a execução não sobrevivem a uma nova publicação, e
trocar artefatos só vale depois de publicar de novo.

## Medições

**Referência local (03/11/2026, DL-06):** 2 vCPU, Python 3.13, Streamlit 1.64 (versão
anterior ao 1.66.1), artefatos
reais: memória de cerca de 600 MB com três páginas abertas; consulta entre 0,4 e 1,4 s;
primeira abertura do territorial em 10,4 s e as seguintes em 2,2 s.

**Ambiente de desenvolvimento (16/11/2026):** `medir_desempenho.py` com as quatro
páginas no mesmo processo: carga do territorial em 2,8 s; consulta p95 entre 65 ms
(Início) e 370 ms (Recorte territorial); pico de memória de cerca de 1,2 GB. O pico é o
dobro da estimativa de 03/11 e fica dentro dos 2 GB da VM compartilhada, mas com margem
menor; por isso a medição no Replit é obrigatória antes de fechar a DL-06.

**Replit (beta, 19/11/2026):** publicação em
<https://radarenem-projetoaplicado3-kirasapiens.replit.app>, Reserved VM compartilhada
(`e2-small`, 0,5 vCPU, 2 GB), região South America, monitoramento ligado e análises de
visitantes desligadas (R6). Publicada às 00:10 (horário de Brasília) e no ar às 00:18.
Os dois JSON estão em [`medicoes/`](medicoes/).

| Medida | Valor | Como foi medido |
| --- | --- | --- |
| Memória da publicação | pico de 40,9% dos 2 GiB (cerca de 838 MiB), média de 782 MiB | Painel de Monitoramento, 00:30 a 00:50, com o aquecimento das 4 páginas e as medições pela rede |
| CPU da publicação | média de 16,3%, pico de 50,0% da cota de 0,5 vCPU | Painel de Monitoramento, mesmo intervalo |
| Carga do Recorte territorial (primeira abertura) | 4,1 s (Início: 4,2 s; Equidade: 0,95 s; Capital: 0,73 s) | `medir_desempenho.py --ambiente replit`, no Shell do Replit (ressalva 1) |
| Consulta p50 / p95 por página | Início 52 / 70 ms; Equidade 179 / 255 ms; Territorial 308 / 416 ms; Capital 294 / 407 ms | `medir_desempenho.py --ambiente replit`, no Shell do Replit (200 consultas por página; ressalva 1) |
| Pico de memória com as 4 páginas no mesmo processo | 1.310 MB | `medir_desempenho.py --ambiente replit`, no Shell do Replit (ressalva 1) |
| Saúde p50 / p95 pela rede | `/_stcore/health` 402 / 764 ms; página inicial 233 / 582 ms; 0 falhas em 40 requisições | `checar_saude.py --gravar` |
| Resultado na tela pelo link público | as 4 páginas mostraram o resultado (Matemática 650: Brasil 81,4% em todas) | Teste manual e do agente no navegador, 19/11 |
| Tempo até o resultado aparecer (navegador, 10 repetições por página) | não medido na beta | Fica para o teste de usabilidade da AV6 |
| Artefatos expostos | nenhum (`[]`) | `checar_saude.py` |
| Tempo de publicação (primeira publicação bem-sucedida) | cerca de 8 min, do clique ao app no ar. O botão já se chamava *Republicar* porque a tentativa de 18/11, às 18:40, foi bloqueada pela verificação de segurança antes de ir ao ar | Logs da publicação (19/11, 03:10:33 a 03:18:31 UTC) |
| Tempo de republicação (24/11, identidade visual do PR #38) | cerca de 3 min, do clique ao app no ar | Logs da publicação (24/11, 10:59:47 a 11:02:51) |
| Tempo para recriar a publicação do zero (RTO) | não medido | Do import ao link no ar |

**Republicação de 24/11/2026 (PR #38):** `checar_saude.py --vezes 20` pelo agente, às
11:05: 0 falhas em 40 requisições; `/_stcore/health` com p50 de 390 ms e p95 de 732 ms;
página inicial com p50 de 222 ms e p95 de 593 ms; `artefatos_expostos` vazio. Os tempos
ficaram no mesmo nível da beta: os logotipos e o CSS neon não pesaram na resposta.

**Pente fino da AV6 (24/11/2026):** os artefatos passaram para `st.cache_resource`, sem a
cópia que o `st.cache_data` fazia a cada clique (37 MB no Recorte territorial). Uma
execução completa da página territorial caiu de 611 ms para 23 ms com 1 CPU. Detalhes em
[`docs/qa/relatorio-qa-av6.md`](../qa/relatorio-qa-av6.md), seção 3.

**Leitura.** Todas as consultas ficaram abaixo de 0,5 s, muito dentro da meta de 3 s
(RNF02). A primeira abertura do territorial levou 4,1 s no Shell do Replit (4 CPUs); esse
número não é comparável aos 10,4 s de 03/11 (2 vCPU, Streamlit 1.64) e não mede a VM
publicada (ressalva 1). A publicação usou no pico cerca de 41% dos 2 GiB, então a VM
compartilhada basta e a VM dedicada da DL-08 (item 5) não é necessária.

Duas ressalvas para ler os números:

1. O `medir_desempenho.py` roda no *Shell* do projeto, que é o ambiente de trabalho do
   Replit (4 CPUs visíveis), e não na VM publicada. Por isso a carga, a consulta e os
   1.310 MB são do Replit, mas não da máquina de 0,5 vCPU. A VM publicada é medida pela
   rede (`checar_saude.py`) e pelo painel de Monitoramento. Os 1.310 MB também somam as
   4 páginas num único processo, o que é mais pesado que a publicação real.
2. O campo `versao_codigo_git` do JSON (`95f7798`) é o commit que o próprio Replit cria ao
   publicar ("Published your App"). Ele não existe no GitHub. O código publicado é o da
   `main` no merge do PR #35 (`52fcad9`), mais a fixação das dependências do PR #36.
   O rodapé do app mostra o commit dos dados (`94f6a36`), que é o
   merge local feito pelo Replit ao importar a `main`.

## Republicações de 30/11/2026

| Hora (Brasília) | Build | Código | Conferência |
| --- | --- | --- | --- |
| 00:36 | `670fea32` | `c93ba9b` (pente fino do PR #39, tag `v1.0`, e medição do PR #45) | `checar_saude.py`: saúde 20 de 20 e nenhum artefato exposto. Houve dois builds manuais (00:28 e 00:36); vale o segundo. O Replit acrescentou pacotes Nix ao `.replit` no commit automático `71751ae` (autor "Deployment") |
| 09:53 a 09:56 | `ae45ab86` | `c212a7f` (merge do PR #46, v1.0.1) | Commit automático `b86721c` ("Published your App") sem diferença contra `c212a7f`, inclusive no `.replit`. Manifesto auditado às 09:46 com `versao_codigo_git` = `c212a7f`. Logs sem erro nem falta de memória (as 42 falhas de health são da inicialização). `checar_saude.py --vezes 20` às 10:05: saída 0, saúde e página 20 de 20, `privacidade: protegido` |

Depois da segunda republicação, o monitor foi disparado à mão às 10:17
([execução 46426945669](https://github.com/gilas-byte/projetoAplicado3/actions/runs/46426945669)):
sucesso, `/_stcore/health` com p50 de 616 ms, página inicial com p50 de 679 ms, nenhum
artefato exposto e nenhuma sondagem inconclusiva. Os agendamentos não tinham rodado desde
as 23:45 de 29/11.

## Antes x depois pelo navegador (issue #43, tarefas B e F)

Medição de fora do Replit, pelo link público, com `scripts/medir_producao.py` (Playwright
1.60, Chromium 148), na mesma máquina e na mesma rede, 5 execuções por consulta, cada uma
numa sessão nova. Consulta representativa (item 9 do checklist): Recorte territorial,
Matemática, edição 2022, nota 650, UF SC. Controle: página Início com a mesma nota. As 20
execuções mostraram o valor esperado (Brasil 81,4%) e nenhuma falhou.

- **Antes:** 29/11/2026, 23:17 (Brasília), produção com o código do PR #38 (rodapé
  `f2d6a92`), artefatos com `st.cache_data`. Arquivo
  [`producao-antes-2026-11-29.json`](medicoes/producao-antes-2026-11-29.json).
- **Depois:** 30/11/2026, 10:14 (Brasília), v1.0.1 (rodapé `c212a7f`), artefatos com
  `st.cache_resource` (PR #39) e o cache do territorial frio. Arquivo
  [`producao-depois-2026-11-30.json`](medicoes/producao-depois-2026-11-30.json).

Tempos em segundos. "Seguintes" são as execuções 2 a 5 (p50 / p95; com 4 execuções, o p95
é o maior valor).

| Consulta | Medida | Antes | Depois | Variação (p50) |
| --- | --- | --- | --- | --- |
| Territorial | Primeira abertura (carga) | 18,0 | 13,3 | −26% |
| Territorial | Primeira execução: clique até o resultado | 2,15 | 1,14 | −47% |
| Territorial | Primeira execução: clique até a página completa | 5,4 | 11,7 | não comparável (ver nota) |
| Territorial | Seguintes: carga | 3,24 / 3,57 | 4,27 / 5,14 | +32% |
| Territorial | Seguintes: clique até o resultado | 1,82 / 1,84 | 1,01 / 1,01 | −45% |
| Territorial | Seguintes: clique até a página completa | 4,06 / 4,15 | 1,31 / 1,37 | não comparável (ver nota) |
| Início | Seguintes: carga | 2,09 / 2,19 | 4,38 / 4,85 | +110% |
| Início | Seguintes: clique até o resultado | 0,51 / 0,59 | 0,34 / 0,34 | −34% |
| Início | Seguintes: clique até a página completa | 1,92 / 2,00 | 0,43 / 0,45 | não comparável (ver nota) |

**Limitações.** As duas medições foram feitas em horários diferentes (antes às 23h, depois
às 10h), e a rede do computador da equipe não foi medida nos dois horários. O monitor, que
mede sempre da mesma origem (GitHub Actions), não mostra servidor mais lento no "depois"
(health com p50 de 616 ms às 10:17 de 30/11, contra 722 ms às 23:45 de 29/11).

**"Página completa" não é comparável.** Cada execução abre uma sessão nova do navegador,
como numa primeira visita. O componente de gráficos do Streamlit (4,7 MB) só é baixado
depois do clique, e o servidor entrega os arquivos sem compressão. O script considera a
página pronta depois de 1 s sem mudança no conteúdo. No "depois", ele encerrou antes de o
gráfico ser desenhado: as capturas mostram o espaço reservado no lugar da barra. No
"antes", o gráfico entrou na conta. Conferido em navegador comum em 30/11 às 10:41: os
gráficos são desenhados normalmente em produção.

**Ganho comparável:** do clique até o resultado, o territorial caiu de 1,82 s para 1,01 s
(−45%; na primeira execução, de 2,15 s para 1,14 s), e a página inicial, de 0,51 s para
0,34 s (−34%), na mesma máquina e no mesmo custo. É o efeito do `st.cache_resource`, que
deixou de copiar o artefato (até 37 MB) a cada execução.

**Hipóteses para as pioras.** A carga mais lenta e a primeira consulta do territorial
(11,7 s até a página completa, com o resultado em 1,1 s) incluem o download do front-end
sem compressão, cerca de 9 MB numa primeira visita, pela rede do cliente. Na primeira
consulta pode ter contado também o processo novo: ele nasceu às 09:56, e aquela foi a
primeira requisição dele. O código da v1.0.1 não acrescentou trabalho na abertura da
página.

**Para a v1.1:** (1) o `medir_producao.py` deve esperar os gráficos desenhados
(`.js-plotly-plot .main-svg`) antes de marcar "completo"; (2) avaliar compressão dos
arquivos estáticos, o que reduziria a primeira visita.

## Checklist de privacidade antes de divulgar o link

Conferido na beta em 18 e 19/11/2026:

- [x] Projeto do Replit privado (a publicação é pública; o projeto, não).
- [x] `git status` no Replit não lista nenhum `.parquet` ou `.csv`.
- [x] `python scripts/auditar_artefatos.py` termina com `OK`.
- [x] `python scripts/checar_saude.py <url>` termina sem falha e com
      `"artefatos_expostos": []`. O servidor de estáticos está ligado
      (`enableStaticServing`) só para `app/static/` (fontes IBM Plex, licença OFL); `data/`
      fica fora dessa pasta e caminho com `..` volta 400 (DL-09).
      `showErrorDetails = "type"` esconde valores digitados nos erros.
- [x] `python scripts/verificar_piso.py` passa.
- [x] Análises de visitantes do Replit desligadas e widget de feedback desligado (R6: nada do
      que o visitante digita é gravado).

## Encerramento da publicação (14/12/2026)

Depois da nota da entrega final de Computação em Nuvem, o PO cancelou a publicação no painel
de publicação do Replit ("Cancelar publicação"; "Pausar" manteria a cobrança da VM), e o
agendamento do monitor externo foi removido (DL-13). Prints da confirmação e do status "Não
publicado" em [`evidencias/encerramento-2026-12-14/`](evidencias/encerramento-2026-12-14/). O link
público deixou de responder. O projeto privado do Replit continua guardado; para publicar
de novo, seguir o passo a passo acima e o `RUNBOOK.md`, seções 4 e 10.
