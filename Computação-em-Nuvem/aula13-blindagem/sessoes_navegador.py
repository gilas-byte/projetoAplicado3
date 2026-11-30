"""Sessões reais de usuário em paralelo, em navegadores sem tela (complemento do Desafio 2.1).

As requisições HTTP do teste_carga_obs.py não executam o código do Radar ENEM: no Streamlit,
o app roda quando a página abre o WebSocket. Aqui, N sessões abrem ao mesmo tempo a página
pedida e esperam o app desenhá-la; o script mede o tempo até a página aparecer.

Uso: python3 sessoes_navegador.py N rota texto_esperado [base_url]
Ex.: python3 sessoes_navegador.py 8 /Recorte_territorial "Recorte territorial"
Precisa do Playwright (pip install playwright && playwright install chromium).
"""

import asyncio
import statistics
import sys
import time

from playwright.async_api import async_playwright

N = int(sys.argv[1])
ROTA = sys.argv[2]
TEXTO = sys.argv[3]
BASE = sys.argv[4] if len(sys.argv) > 4 else "http://localhost:8082"


async def sessao(navegador, i, tempos, falhas):
    contexto = await navegador.new_context()
    pagina = await contexto.new_page()
    t0 = time.perf_counter()
    try:
        await pagina.goto(BASE + ROTA, timeout=60000)
        await pagina.get_by_text(TEXTO).first.wait_for(timeout=60000)
        tempos.append(time.perf_counter() - t0)
        await pagina.wait_for_timeout(5000)  # mantém a sessão aberta enquanto as outras chegam
    except Exception as erro:
        falhas.append(f"sessão {i}: {type(erro).__name__}")
    finally:
        await contexto.close()


async def main():
    tempos, falhas = [], []
    async with async_playwright() as p:
        navegador = await p.chromium.launch()
        await asyncio.gather(*(sessao(navegador, i, tempos, falhas) for i in range(N)))
        await navegador.close()
    print(f"{N} sessões em {ROTA}: {len(tempos)} desenharam a página, {len(falhas)} falharam")
    if tempos:
        print(f"Tempo até a página: média {statistics.mean(tempos):.1f} s | "
              f"mínimo {min(tempos):.1f} s | máximo {max(tempos):.1f} s")
    for f in falhas:
        print(" ", f)


asyncio.run(main())
