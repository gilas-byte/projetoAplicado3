# Apresentação AV7 — Radar ENEM (Equipe A)

Apresentação final para a banca do Projeto Aplicado III, realizada em 01/12/2026. O PDF dos slides foi enviado no AVA na mesma data e está versionado em [`AV7_Pitch_Banca_RadarENEM_EquipeA.pdf`](AV7_Pitch_Banca_RadarENEM_EquipeA.pdf) (25 slides, 16:9).

- **Elaboração dos slides:** Samuel Silva de Rezende (PO).
- **Aplicação demonstrada:** https://radarenem-projetoaplicado3-kirasapiens.replit.app (v1.0.1, commit `c212a7f`).
- **Repositório:** https://github.com/gilas-byte/projetoAplicado3

## 1. Critérios de avaliação

| Critério | Peso | Onde é atendido |
| --- | --- | --- |
| Clareza, organização e domínio do conteúdo | 20% | Roteiro em seções, uma ideia por slide e apresentação dividida entre os três integrantes |
| Descrição do problema e da solução | 20% | Slides 3 a 8 (dor, proposta, solução e boas práticas) |
| Demonstração prática do sistema em funcionamento | 30% | Slide 10 (demo ao vivo no link público) e slides 11 a 14 (telas de reserva) |
| Qualidade técnica da solução apresentada | 20% | Slides 15 a 22 (rigor analítico, arquitetura, pipeline, requisitos, módulos, resultados, nuvem e governança) |
| Capacidade de argumentação e respostas à banca | 10% | Perguntas da banca após o slide 25 |

## 2. Estrutura e divisão da fala

| Slides | Seção | Apresentador |
| --- | --- | --- |
| 1 a 10 | Apresentação, dor, proposta, solução e boas práticas (perfis, acessibilidade, cores), perguntas e demo | Samuel |
| 11 a 15 | Funções na prática (Início, Equidade, Territorial, Capital) e rigor analítico | Vinícius |
| 16 a 22 | Arquitetura, pipeline e stack, requisitos, módulos autorais, resultados, nuvem, qualidade e governança | Guilherme |
| 23 a 25 | Valor gerado, próximos passos e fechamento com os QR codes | Samuel |

## 3. Fontes dos números

Os números dos slides vêm da `main` e dos relatórios já entregues: AV3 (`docs/relatorio/AV3.md`), AV4 (`docs/av4/`), AV6 (`docs/av6/`), decisões (`docs/decisoes/README.md`), benchmark (`docs/stack/`) e entrega de Computação em Nuvem (`Computação-em-Nuvem/entrega-final/`). Os prints da plataforma foram capturados da v1.0.1 com os artefatos auditados (`artefatos.sha256`). A contagem de testes (311) é a saída de `python -m pytest -q` em 01/12/2026.

## 4. Notas sobre os slides

Precisões registradas na revisão do PR #52, sem alterar o PDF enviado no AVA:

1. **Slide 19 (testes por módulo):** 49, 59 e 70 são as contagens da `main` em 01/12/2026. Nas tags de autoria citadas no mesmo slide, as contagens são 42 (`av4-equidade-samuel`), 59 (`av4-territorial-vinicius`) e 69 (`av4-capital-gilas`). A diferença vem dos testes acrescentados depois das tags, no pente fino da v1.0 e na v1.0.1.
2. **Slide 2 (autoria única de cada módulo):** a autoria única vale para as regras de negócio e a lógica de cada módulo em `scripts/`, com uma exceção de 1 linha em `scripts/equidade.py`. As páginas do app em `app/pages/` têm linhas de mais de um integrante, por causa dos ajustes de interface e QA feitos em conjunto.
3. **Slide 18 (RNF02, resposta em até 3 s):** há uma exceção registrada. A primeira abertura do Recorte territorial depois de uma publicação ou reinício leva cerca de 4,1 s. As consultas seguintes ficam abaixo da meta.
4. **Slides 18 e 21 (1,01 s e −45%):** os dois números são do Recorte territorial, do clique ao resultado, nas consultas seguintes à primeira. Na página inicial, a mesma medição mostrou ganho de 34% (0,51 s para 0,34 s). Detalhes na tabela antes × depois de `Computação-em-Nuvem/entrega-final/relatorio-nuvem.md`.
