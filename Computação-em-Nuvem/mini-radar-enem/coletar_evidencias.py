"""Constroi a imagem v2, sobe um container temporario e grava a evidencia da execucao.

Uso, a partir de qualquer pasta:  python mini-radar-enem/coletar_evidencias.py
Usa a porta 8080 do computador e remove o container ao terminar.
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).resolve().parent
SAIDA = PASTA / "docs" / "evidencias" / "container-v2.txt"
IMAGEM = "radar-enem:v2"
CONTAINER = "radar-enem-evidencia"
BASE = "http://localhost:8080"
ROTAS = ("/", "/health", "/aluno/Vinicius", "/nota/650", "/nota/550", "/info")
CODIGOS_DE_COR = re.compile(r"\x1b\[[0-9;]*m")


def docker(*args: str) -> str:
    """Executa um comando docker e devolve o comando seguido da saida."""
    comando = ["docker", *args]
    try:
        r = subprocess.run(
            comando, cwd=PASTA, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
    except FileNotFoundError:
        sys.exit("Docker nao encontrado. Instale ou abra o Docker Desktop e rode o script de novo.")
    saida = (r.stdout + r.stderr).strip()
    if r.returncode != 0:
        sys.exit(f"Falhou: {' '.join(comando)}\n{saida}")
    return f"$ {' '.join(comando)}\n{saida}\n"


def consultar(rota: str) -> str:
    with urllib.request.urlopen(BASE + rota, timeout=5) as resposta:
        return f"$ GET {BASE}{rota} -> {resposta.status}\n{resposta.read().decode().strip()}\n"


def aguardar_api() -> None:
    for _ in range(30):
        try:
            consultar("/health")
            return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(1)
    sys.exit("A API nao respondeu em 30 s. Logs:\n" + docker("logs", CONTAINER))


def main() -> None:
    print("Construindo a imagem (a primeira vez baixa o python:3.12-slim)...")
    docker("build", "-t", IMAGEM, ".")
    blocos = [f"Evidencia gerada em {datetime.now():%d/%m/%Y %H:%M:%S}\n", docker("images", IMAGEM)]
    docker(
        "run", "-d", "--name", CONTAINER, "-p", "8080:5000",
        "-e", "AMBIENTE=producao", "-e", "VERSAO_APP=2.0", IMAGEM,
    )
    try:
        aguardar_api()
        blocos.append(docker("ps", "--filter", f"name={CONTAINER}"))
        blocos.extend(consultar(rota) for rota in ROTAS)
        blocos.append(docker("logs", CONTAINER))
    finally:
        docker("rm", "-f", CONTAINER)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(CODIGOS_DE_COR.sub("", "\n".join(blocos)), encoding="utf-8")
    print(f"OK. Evidencia gravada em {SAIDA}")


if __name__ == "__main__":
    main()
