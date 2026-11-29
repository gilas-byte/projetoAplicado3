# teste_carga_obs.py — Rajada concorrente mista (script do roteiro da Aula 13, Desafio 2.1).
# Só biblioteca padrão. Ajustes para o Radar ENEM:
# - BASE_URL é o proxy da pilha das Aulas 11 e 13; ROTAS usa as rotas reais do Streamlit;
# - total de requisições e de threads podem vir da linha de comando (padrão: 200 e 10);
# - "/rota-inexistente-404" do roteiro fica na lista para mostrar que o Streamlit responde 200
#   a qualquer caminho desconhecido (devolve a página inicial); o 404 real vem de /media/.
#
# Uso: python3 teste_carga_obs.py [total] [threads] [base_url]
import statistics
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

TOTAL = int(sys.argv[1]) if len(sys.argv) > 1 else 200
THREADS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
BASE_URL = sys.argv[3] if len(sys.argv) > 3 else "http://localhost:8082"
ROTAS = ["/_stcore/health", "/", "/rota-inexistente-404", "/media/inexistente-404.png"]


def chamar(i):
    rota = ROTAS[i % len(ROTAS)]
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(BASE_URL + rota, timeout=5) as r:
            r.read()
            return (rota, r.status, (time.perf_counter() - t0) * 1000)
    except urllib.error.HTTPError as e:
        return (rota, e.code, (time.perf_counter() - t0) * 1000)
    except Exception:
        return (rota, 0, (time.perf_counter() - t0) * 1000)


inicio = time.perf_counter()
with ThreadPoolExecutor(max_workers=THREADS) as ex:
    resultados = list(ex.map(chamar, range(TOTAL)))
duracao = time.perf_counter() - inicio

status_count = {}
por_rota = {}
for rota, code, _ in resultados:
    status_count[code] = status_count.get(code, 0) + 1
    por_rota.setdefault(rota, {}).setdefault(code, 0)
    por_rota[rota][code] += 1
tempos = sorted(t for _, _, t in resultados)
p95 = tempos[int(len(tempos) * 0.95)]
print(f"{TOTAL} requisições, {THREADS} threads, {duracao:.2f} s ({TOTAL / duracao:.0f} req/s)")
print("Status HTTP:", dict(sorted(status_count.items())))
for rota, codigos in por_rota.items():
    print(f"  {rota}: {codigos}")
print(f"Media: {statistics.mean(tempos):.1f} ms | p95: {p95:.1f} ms | Max: {max(tempos):.1f} ms")
