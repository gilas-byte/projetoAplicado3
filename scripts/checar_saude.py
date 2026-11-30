#!/usr/bin/env python3
"""Confere se o app publicado responde e mede o tempo de resposta pela rede.

Faz N requisições ao endpoint de saúde do Streamlit (/_stcore/health) e à
página inicial, com um intervalo entre elas, e informa o status HTTP e os tempos
p50, p95 e máximo. Serve para três coisas da AV6:

- evidência de que o link público está no ar (validação da aplicação em nuvem);
- tempo de resposta pela rede, que scripts/medir_desempenho.py não mede;
- monitoramento simples: rodar de tempos em tempos ou apontar um serviço externo de
  disponibilidade (UptimeRobot, por exemplo) para a mesma URL de saúde;
- conferência de privacidade: tenta baixar os artefatos por caminhos óbvios (inclusive
  pelo servidor de arquivos estáticos, com "..") e falha se algum responder com um
  arquivo Parquet (ADR-001: a CDF exata nunca pode ser servida). Uma sondagem sem
  resposta, ou com um status que não é recusa definitiva (5xx, 429, 408...), é
  "inconclusiva" e também falha: não prova que o artefato está protegido.

Código de saída: 2 se algum artefato foi servido; 1 se o endpoint de saúde, a página
inicial ou alguma sondagem falharam; 0 se tudo respondeu e nada foi exposto.

Mede só o primeiro carregamento HTTP: o resultado de uma consulta chega depois,
pela conexão WebSocket do Streamlit, e é medido à parte (docs/deploy/replit.md).
Nenhum dado é enviado ao app.

Uso:
  python scripts/checar_saude.py https://radar-enem.replit.app
  python scripts/checar_saude.py https://radar-enem.replit.app --vezes 30 --intervalo 2 --gravar
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "deploy" / "medicoes"


AGENTE = "radar-enem-saude"
# Status HTTP que significam "o servidor examinou o caminho e recusou": a sondagem prova
# que o artefato não foi entregue. Os demais (429, 408, 5xx...) deixam a sondagem inconclusiva.
RECUSAS_DEFINITIVAS = frozenset({400, 403, 404, 405, 410})


def requisitar(url: str, tempo_limite: float) -> tuple[int | None, float]:
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENTE}),
                                    timeout=tempo_limite) as resposta:
            resposta.read()
            status = resposta.status
    except urllib.error.HTTPError as erro:
        status = erro.code
    except (urllib.error.URLError, TimeoutError, OSError):
        status = None
    return status, (time.perf_counter() - inicio) * 1000


ARTEFATOS = ("dist_notas", "dist_exata", "dist_equidade", "dist_territorial", "dist_capital")
CAMINHOS_SONDADOS = (
    "/data/analytics/{a}.parquet",
    "/app/static/../../data/analytics/{a}.parquet",
    "/app/static/%2e%2e/%2e%2e/data/analytics/{a}.parquet",
    "/app/static/..%2F..%2Fdata%2Fanalytics%2F{a}.parquet",
    "/{a}.parquet",
)


def sondar_artefatos(base: str, tempo_limite: float) -> dict[str, list[str]]:
    """Tenta baixar cada artefato pelos caminhos sondados e separa o resultado em três.

    - "expostos": o caminho devolveu um Parquet (assinatura PAR1). Deve ser lista vazia.
    - "inconclusivos": a sondagem não chegou a uma resposta útil (tempo esgotado, conexão
      recusada, DNS, ou um status que não é recusa definitiva: 5xx, 429, 408...). Não
      prova que o artefato está protegido, então também falha.
    - os demais caminhos responderam (200 com a própria página do Streamlit, ou uma recusa
      definitiva: 400, 403, 404, 405, 410) sem entregar um Parquet: protegidos.

    O Streamlit responde 200 com a própria página para caminhos desconhecidos, então o
    status não basta: o que importa é o conteúdo não ser um Parquet.
    """
    expostos, inconclusivos = [], []
    for modelo in CAMINHOS_SONDADOS:
        for artefato in ARTEFATOS:
            caminho = modelo.format(a=artefato)
            try:
                # Mesmo User-Agent da checagem de saúde: um bloqueio por agente (403 só para
                # "Python-urllib") não pode virar "protegido" (revisão do PR #46).
                requisicao = urllib.request.Request(base + caminho, headers={"User-Agent": AGENTE})
                with urllib.request.urlopen(requisicao, timeout=tempo_limite) as r:
                    if r.read(4) == b"PAR1":
                        expostos.append(caminho)
            except urllib.error.HTTPError as erro:
                # Só as recusas definitivas do caminho contam como protegido (o Streamlit
                # responde 400 a ".."). Qualquer outro status, como 429 (limite de requisições),
                # 408 (tempo esgotado) ou 5xx (app caído atrás do proxy), quer dizer que o
                # servidor nem examinou o caminho: inconclusivo (revisão do PR #46).
                if erro.code not in RECUSAS_DEFINITIVAS:
                    inconclusivos.append(caminho)
            except (urllib.error.URLError, TimeoutError, OSError):
                inconclusivos.append(caminho)
    return {"expostos": expostos, "inconclusivos": inconclusivos}


def artefatos_expostos(base: str, tempo_limite: float) -> list[str]:
    """Caminhos que devolveram um Parquet (mantido para quem só precisa dessa lista)."""
    return sondar_artefatos(base, tempo_limite)["expostos"]


def codigo_de_saida(resultado: dict) -> int:
    """2 se algum artefato foi servido; 1 se a saúde, a página inicial ou alguma sondagem
    falharam; 0 se tudo respondeu e nada foi exposto."""
    if resultado["artefatos_expostos"]:
        return 2
    if (resultado["saude"]["falhas"] or resultado["pagina_inicial"]["falhas"]
            or resultado["sondagens_inconclusivas"]):
        return 1
    return 0


def resumir(medidas: list[tuple[int | None, float]]) -> dict:
    tempos = sorted(t for s, t in medidas if s == 200)
    falhas = sum(1 for s, _ in medidas if s != 200)
    saida = {"requisicoes": len(medidas), "falhas": falhas}
    if tempos:
        p = lambda q: tempos[min(len(tempos) - 1, int(q * len(tempos)))]  # noqa: E731
        saida.update(p50_ms=round(p(0.5), 1), p95_ms=round(p(0.95), 1), max_ms=round(tempos[-1], 1))
    return saida


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", help="endereco publico do app, sem barra no fim")
    parser.add_argument("--vezes", type=int, default=20)
    parser.add_argument("--intervalo", type=float, default=1.0, help="segundos entre requisicoes")
    parser.add_argument("--tempo-limite", type=float, default=30.0)
    parser.add_argument("--gravar", action="store_true", help="grava em docs/deploy/medicoes/")
    args = parser.parse_args()
    base = args.url.rstrip("/")

    saude, pagina = [], []
    for i in range(args.vezes):
        saude.append(requisitar(f"{base}/_stcore/health", args.tempo_limite))
        pagina.append(requisitar(f"{base}/", args.tempo_limite))
        if i < args.vezes - 1:
            time.sleep(args.intervalo)

    resultado = {
        "url": base,
        "medido_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "primeira_requisicao_ms": round(saude[0][1], 1),
        "saude": resumir(saude),
        "pagina_inicial": resumir(pagina),
    }
    sondagem = sondar_artefatos(base, args.tempo_limite)
    resultado["artefatos_expostos"] = sondagem["expostos"]
    resultado["sondagens_inconclusivas"] = sondagem["inconclusivos"]
    resultado["privacidade"] = ("exposto" if sondagem["expostos"]
                                else "inconclusivo" if sondagem["inconclusivos"] else "protegido")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    if args.gravar:
        SAIDA.mkdir(parents=True, exist_ok=True)
        arquivo = SAIDA / f"saude-{datetime.now().strftime('%Y-%m-%d-%H%M')}.json"
        arquivo.write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Gravado em {arquivo.relative_to(RAIZ)}")
    if resultado["artefatos_expostos"]:
        print("FALHA DE PRIVACIDADE: artefato servido em " + ", ".join(resultado["artefatos_expostos"]))
    if resultado["sondagens_inconclusivas"]:
        print(f"SONDAGEM INCONCLUSIVA: {len(resultado['sondagens_inconclusivas'])} caminho(s) sem resposta "
              "ou com erro do servidor (5xx, 429, 408...); a proteção desses caminhos não foi "
              "comprovada nesta execução")
    if resultado["pagina_inicial"]["falhas"]:
        print(f"FALHA: a página inicial falhou em {resultado['pagina_inicial']['falhas']} requisição(ões)")
    return codigo_de_saida(resultado)


if __name__ == "__main__":
    sys.exit(main())
