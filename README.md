# 📚​ Projeto Aplicado 3

> Repositório Oficial para o grupo de projeto aplicado 3 Unisenai

> **Projeto acadêmico encerrado em 14/12/2026.** O Radar ENEM foi entregue e avaliado no
> Projeto Aplicado III e em Computação em Nuvem, e a publicação no Replit foi desligada
> (DL-13). Entregas, notas, feedbacks e lições em
> [`docs/encerramento.md`](docs/encerramento.md). O repositório fica como registro e
> portfólio da equipe.

<p align="center">
    <img src="media/unisenaipj.png" alt="Imagem representativa do nosso grupo de PJ3" width="55%">
</p>

---

## 👥​ Integrantes


| Nome | Cargo |
| --- | -- |
|**Samuel Silva de Rezende**|`Líder / Product Owner`|
|**Vinícius Joacir dos Anjos**|`Líder de Desenvolvimento e IA`|
|**Guilherme da Silva Anselmo**|`QA, Validações, Integridade e Segurança · Design e Frontend`|

---

## 🌐 Aplicação publicada

**https://radarenem-projetoaplicado3-kirasapiens.replit.app** (fora do ar desde 14/12/2026,
no encerramento do projeto; DL-13)

Publicada em 19/11/2026 no Replit (Reserved VM, 0,5 vCPU e 2 GB, região South America) e
republicada em 24/11/2026 com a identidade visual nova (PR #38). QA, segurança e
otimização da AV6 em [`docs/qa/relatorio-qa-av6.md`](docs/qa/relatorio-qa-av6.md).
Decisão em [`docs/decisoes/README.md`](docs/decisoes/README.md) (DL-06 e DL-08);
procedimento e medições em [`docs/deploy/replit.md`](docs/deploy/replit.md).
Operação da produção (health check, logs, alerta, incidentes, rollback e backup) em
[`RUNBOOK.md`](RUNBOOK.md).

---

## 🔒 Protecao de dados (LGPD)

Os microdados nunca vao para o repositorio e nenhum grupo com menos de 100
participantes e publicado. Regras completas e checklist de PR em
[`docs/privacidade.md`](docs/privacidade.md). Antes de abrir um PR que
toque dados:

```
./.venv/bin/python scripts/verificar_piso.py
```

---

## ⚙️ Pipeline de dados

Stack decidida por benchmark em [`docs/stack/`](docs/stack/README.md).
Com os zips do INEP extraidos em `data/raw/`:

```
./scripts/verify_raw.sh                        # confere os hashes da fonte
./.venv/bin/python scripts/etl.py              # RAW -> TRUSTED -> ANALYTICS (~1 min)
./.venv/bin/python scripts/equidade.py         # modulo Equidade socioeconomica (dist_equidade.parquet)
./.venv/bin/python scripts/territorial.py      # modulo Recorte territorial (dist_territorial.parquet, ~5 min)
./.venv/bin/python scripts/capital_escolar.py   # modulo Capital escolar familiar (dist_capital.parquet)
./.venv/bin/python -m unittest discover tests  # testes com dados sinteticos
./.venv/bin/streamlit run app/app.py            # app (MVP)
```

Saidas locais (fora do git): `data/trusted/enem/ano=<ano>/` com as colunas
do contrato e a flag `elegivel`, o manifesto com hash e funil de cada
edicao, e `data/analytics/dist_notas.parquet` para histogramas (faixas protegidas),
`data/analytics/dist_exata.parquet` para percentis populacionais exatos e
`data/analytics/_manifesto_analytics.json` para verificacao de integridade.

O aplicativo usa **duas estruturas agregadas distintas**: as faixas (histogramas)
e a CDF exata de notas (percentis sem interpolacao). O arquivo exato contem
frequencias que podem ser inferiores a 100 por nota e deve ficar restrito ao
backend, nunca disponibilizado como download, arquivo estatico ou API.
O publico recebe somente percentis arredondados e histogramas com piso de grupo.
Nenhum registro individual ou identificador de inscricao e carregado online.

---

## 🧩 Modulos comparativos (AV4)

| Modulo | Autor | Codigo | Testes | Regras |
| --- | --- | --- | --- | --- |
| Equidade socioeconomica | Samuel Silva de Rezende | `scripts/equidade.py`, `app/pages/1_Equidade_socioeconomica.py` | `tests/test_equidade.py` | [DL-03](docs/decisoes/README.md#dl-03--regras-do-módulo-equidade-socioeconômica) |
| Recorte territorial | Vinícius Joacir dos Anjos | `scripts/territorial.py`, `app/pages/2_Recorte_territorial.py` | `tests/test_territorial.py` | [DL-04](docs/decisoes/README.md#dl-04--regras-do-módulo-recorte-territorial) |
| Capital escolar familiar | Guilherme da Silva Anselmo | `scripts/capital_escolar.py`, `app/pages/3_Capital_escolar_familiar.py` | `tests/test_capital_escolar.py` | [DL-05](docs/decisoes/README.md#dl-05--regras-do-módulo-capital-escolar-familiar) |

Decisoes de produto e metodologia: [`docs/decisoes/README.md`](docs/decisoes/README.md).

---

## 📋 Trilha técnica AV3

- [`docs/av3/README.md`](docs/av3/README.md): arquitetura, criterios da AV3,
  limites de testes, plano de verificacao de volumetria e responsabilidades.
- [`docs/av3/DECISAO-001-percentil-exato.md`](docs/av3/DECISAO-001-percentil-exato.md):
  decisao arquitetural sobre percentil exato versus agrupamento para graficos.
- `scripts/estatistica.py`: funcao pura de percentil empirico exato por posto medio.
- `scripts/etl.py`: gera CDF exata, histograma protegido e manifesto de ANALYTICS.
- `tests/test_percentil_exato.py`: exemplos controlados de empate e fronteiras.
- `tests/test_analytics.py`: teste de ponta a ponta (RAW sintetico -> TRUSTED -> ANALYTICS) com calculo independente.
- [`docs/av3/EVOLUCAO-FUTURA-NUVEM.md`](docs/av3/EVOLUCAO-FUTURA-NUVEM.md): possivel evolucao futura (planejamento
  anterior a DL-06, que colocou a hospedagem em teste no Replit): estrutura hipotetica em nuvem, com o Azure apenas como exemplo.
- `.github/workflows/qualidade.yml`: proposta de CI para checagem sintatica,
  testes sinteticos e validacao de piso de divulgacao.

### Verificacao da versao

```sh
python -m compileall -q scripts app tests
python -m unittest discover -s tests -p 'test_percentil_exato.py' -v
python scripts/verificar_piso.py
# Requer as dependencias de requirements.txt (inclui duckdb, streamlit e plotly):
python -m unittest discover -s tests -v
# Requer os CSVs INEP em data/raw/:
python scripts/etl.py
cat data/analytics/_manifesto_analytics.json
```

**Status (24/11/2026):** pipeline executado sobre os microdados oficiais das
quatro edicoes (17.744.217 registros), com divergencia nula entre a
distribuicao exata e a contagem direta (`docs/relatorio/AV3.md` e
`docs/modulos/equidade-resultados.md`). Os testes automatizados, com dados
sinteticos, passam no CI. Modulos na `main`: Equidade socioeconomica, Recorte
territorial e Capital escolar familiar (PR #20); Rede de ensino de origem fora
do escopo (DL-07). Hospedagem: versao beta publicada no Replit em 19/11/2026
(DL-08), link na secao "Aplicacao publicada" acima. Pente fino de QA, seguranca e
otimizacao feito em 24/11/2026 (DL-10): 282 testes, 95% de cobertura no nucleo do
produto, ruff e pip-audit no CI. Correcoes da v1.0.1 (issue #43): monitor, medidas e
validacao da pagina inicial, texto do percentil e auditoria de artefatos; 305 testes.

---

## ​🖥️​ Crie branches para seus pull requests

Para cada feature, fix, docs, etc. repita os seguintes passos

```
git checkout -b nome-mudanca
```

Adicione os arquivos nos quais você alterou e de commit.

```
git add .

git commit -m "minha mudança"
```

E de um git push para sua branch.

```
git push origin nome-mudanca
```

E por fim crie o pull request pela web.

<p align="center">
    <img src ="media/pullrequest.gif" alt="Pull request example"
    width="80%">
    <br><em>Siga os passos no gif e faça seu Pull Request.</em>
</p>

---

**Bora cozinhar ai piazada.**