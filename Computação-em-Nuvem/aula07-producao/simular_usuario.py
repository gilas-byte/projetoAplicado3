"""Abre paginas do Radar ENEM num navegador sem tela, como um usuario faria.

Uso:  python3 simular_usuario.py [pagina ...]   (paginas: inicio, territorial)
Precisa do Playwright (pip install playwright && playwright install chromium).
"""

import sys

from playwright.sync_api import Error, sync_playwright

BASE = "http://127.0.0.1:5000"
ROTAS = {"inicio": "", "territorial": "Recorte_territorial"}

with sync_playwright() as p:
    navegador = p.chromium.launch()
    pagina = navegador.new_page()
    for nome in sys.argv[1:] or ["inicio"]:
        try:
            pagina.goto(f"{BASE}/{ROTAS[nome]}", wait_until="networkidle", timeout=30000)
            pagina.wait_for_timeout(8000)
            alertas = pagina.locator('[data-testid="stAlert"]').all_inner_texts()
            print(f"{nome}: pagina carregada; alertas: {alertas or 'nenhum'}")
        except Error as erro:
            print(f"{nome}: falhou ({str(erro).splitlines()[0]})")
    navegador.close()
