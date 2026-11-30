"""Sobe o container radar-enem, registra o docker stats sem carga e sob carga e o remove.

Uso:  python3 coletar_consumo.py   (precisa da imagem radar-enem:v2 e da porta 5000 livre)
"""

import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

import requests

PASTA = Path(__file__).resolve().parent
SAIDA = PASTA / "evidencias" / "docker-stats.txt"
FORMATO = "{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"
URL = "http://localhost:5000/nota/650"
linhas = []


def registrar(texto):
    print(texto, flush=True)
    linhas.append(texto)


def docker(*args):
    return subprocess.run(["docker", *args], check=True, capture_output=True, text=True).stdout.strip()


def amostra(fase):
    valores = docker("stats", "--no-stream", "--format", FORMATO, "radar-enem")
    registrar(f"{datetime.now():%H:%M:%S}\t{fase}\t{valores}")


def rodar_carga():
    inicio = time.perf_counter()
    subprocess.run([sys.executable, str(PASTA / "carga.py")], check=True, stdout=subprocess.DEVNULL)
    return time.perf_counter() - inicio


def amostrar_sob_carga(quantidade):
    """Repete o carga.py sem intervalo em paralelo, para toda amostra cair durante a carga."""
    parar = threading.Event()
    rodadas = []

    def repetir():
        while not parar.is_set():
            rodadas.append(rodar_carga())

    thread = threading.Thread(target=repetir)
    thread.start()
    try:
        time.sleep(1)
        for _ in range(quantidade):
            amostra("durante a carga")
    finally:
        parar.set()
        thread.join()
    return rodadas


docker("run", "-d", "--name", "radar-enem", "-p", "5000:5000", "radar-enem:v2")
try:
    for _ in range(30):
        try:
            requests.get("http://localhost:5000/health", timeout=2)
            break
        except requests.ConnectionError:
            time.sleep(1)
    time.sleep(5)
    registrar(f"Coleta de {datetime.now():%d/%m/%Y %H:%M}")
    for url in ("http://localhost:5000", URL):
        r = requests.get(url, timeout=5)
        registrar(f"GET {url} -> {r.status_code} {r.text.strip()}")
    registrar("\nhora\tfase\tCPU %\tMEM USAGE / LIMIT\tNET I/O\tBLOCK I/O")
    for _ in range(5):
        amostra("sem carga")
    rodadas = amostrar_sob_carga(15)
    time.sleep(5)
    amostra("apos a carga")
    duracao = rodar_carga()

    tempos = []
    for _ in range(1000):
        t = time.perf_counter()
        requests.get(URL, timeout=5).raise_for_status()
        tempos.append((time.perf_counter() - t) * 1000)
    tempos.sort()
    registrar(f"\ncarga.py sozinho (1000 requisicoes em sequencia): {duracao:.1f} s")
    registrar(f"durante as amostras: {len(rodadas)} execucoes seguidas ({len(rodadas) * 1000} requisicoes)")
    registrar(
        f"latencia em mais 1000 requisicoes, sem docker stats em paralelo: media {sum(tempos) / 1000:.2f} ms, "
        f"p95 {tempos[949]:.2f} ms, max {tempos[-1]:.2f} ms, {1000 / (sum(tempos) / 1000):.0f} req/s"
    )
finally:
    docker("rm", "-f", "radar-enem")
    SAIDA.write_text("\n".join(linhas) + "\n", encoding="utf-8")
