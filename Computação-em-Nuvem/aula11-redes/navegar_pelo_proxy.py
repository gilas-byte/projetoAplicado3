"""Abre o Radar ENEM pelo proxy num navegador sem tela e confere se a página funciona.

O health check só prova que o HTTP passa pelo proxy. A página do Streamlit depende também
da conexão WebSocket (/_stcore/stream); este script confirma que ela abriu e que o app
desenhou a página.

Uso:  python3 navegar_pelo_proxy.py URL [arquivo.png]
Precisa do Playwright (pip install playwright && playwright install chromium).
"""

import re
import sys

from playwright.sync_api import TimeoutError, sync_playwright

url = sys.argv[1]
captura = sys.argv[2] if len(sys.argv) > 2 else None

with sync_playwright() as p:
    navegador = p.chromium.launch()
    pagina = navegador.new_page(viewport={"width": 1280, "height": 900})
    sockets = []
    pagina.on("websocket", lambda ws: sockets.append(ws.url))
    resposta = pagina.goto(url, wait_until="networkidle", timeout=30000)
    # O texto só aparece depois que o servidor desenha a página pelo WebSocket.
    try:
        pagina.get_by_text("Informe suas notas").wait_for(timeout=30000)
    except TimeoutError:
        print(f"HTTP {resposta.status}; tentativas de abrir o WebSocket: {len(sockets)}"
              f" ({sockets[0] if sockets else 'nenhuma'})")
        print("Página desenhada pelo app: não (nada em 30 s)")
        if captura:
            pagina.screenshot(path=captura)
        sys.exit(1)
    pagina.wait_for_timeout(3000)
    texto = pagina.inner_text("body")
    print(f"HTTP {resposta.status}, X-Proxy-Layer: {resposta.headers.get('x-proxy-layer', 'ausente')}")
    print(f"WebSocket aberto: {sockets or 'nenhum'}")
    print(f"Título da aba: {pagina.title()}")
    print("Página desenhada pelo app:", "sim" if "Informe suas notas" in texto else "não")
    versao = re.search(r"Versão do app: ([^.\s]+)", texto)
    print("Versão no rodapé:", versao.group(1) if versao else "não encontrada")
    if captura:
        pagina.screenshot(path=captura)
    navegador.close()
