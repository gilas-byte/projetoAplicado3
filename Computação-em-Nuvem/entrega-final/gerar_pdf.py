"""Gera o PDF único da entrega de Computação em Nuvem a partir de relatorio-nuvem.md.

Markdown → HTML (markdown-it-py) → PDF (Chromium do Playwright). As imagens são lidas do
repositório; os links relativos viram links para o GitHub, para o PDF funcionar sozinho.

Uso, de qualquer pasta:
    python Computação-em-Nuvem/entrega-final/gerar_pdf.py
Requisitos: pip install markdown-it-py playwright && playwright install chromium
"""

from __future__ import annotations

import argparse
import posixpath
import re
import tempfile
from pathlib import Path
from urllib.parse import quote

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[1]
REPO = "https://github.com/gilas-byte/projetoAplicado3/blob/main/"

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm 14mm; }
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 9.6pt; line-height: 1.42;
       color: #1f2933; }
h1 { font-size: 18pt; margin: 0 0 6pt; color: #102a43; }
h2 { font-size: 13.5pt; margin: 16pt 0 6pt; color: #102a43;
     border-bottom: 1.5px solid #9fb3c8; padding-bottom: 2pt; }
h3 { font-size: 11pt; margin: 12pt 0 4pt; color: #243b53; break-after: avoid; }
h2.bloco { break-before: auto; margin-top: 18pt; }
p, ul, ol { margin: 4pt 0; }
li { margin: 1.5pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; font-size: 8.2pt;
        break-inside: auto; }
tr { break-inside: avoid; }
th, td { border: 1px solid #bcccdc; padding: 3pt 4pt; vertical-align: top; text-align: left; }
th { background: #e6eef5; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; background: #f0f4f8;
       padding: 0 2pt; border-radius: 2pt; overflow-wrap: anywhere; }
a { color: #0b69a3; text-decoration: none; }
img { max-width: 100%; display: block; margin: 6pt auto; border: 1px solid #d9e2ec; }
img.diagrama { border: none; width: 100%; max-height: 230mm; object-fit: contain; }
img.captura { max-height: 90mm; width: auto; }
hr { display: none; }
strong { color: #102a43; }
"""


def _link_absoluto(href: str, base: str) -> str:
    """Link relativo ao .md vira link do GitHub; âncoras e URLs ficam como estão."""
    if re.match(r"^(https?:|mailto:|#)", href):
        return href
    caminho = posixpath.normpath(posixpath.join(base, href))
    return REPO + quote(caminho)


def montar_html(md_path: Path) -> str:
    md = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable("table")
    tokens = md.parse(md_path.read_text(encoding="utf-8"))
    base = md_path.parent.relative_to(RAIZ).as_posix()
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag == "h2":
            # Cada bloco do checklist começa numa página nova.
            if tokens[i + 1].content.startswith("Bloco"):
                tok.attrSet("class", "bloco")
        for filho in tok.children or []:
            if filho.type == "link_open":
                filho.attrSet("href", _link_absoluto(filho.attrGet("href") or "", base))
            elif filho.type == "image":
                src = filho.attrGet("src") or ""
                arquivo = (md_path.parent / src).resolve()
                if not arquivo.is_file():
                    raise SystemExit(f"Imagem não encontrada: {src}")
                filho.attrSet("src", arquivo.as_uri())
                filho.attrSet("class", "diagrama" if arquivo.suffix == ".svg" else "captura")
    corpo = md.renderer.render(tokens, md.options, {})
    return (
        "<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Computação em Nuvem: entrega final do Radar ENEM</title><style>{CSS}</style>"
        f"</head><body>{corpo}</body></html>"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--entrada", type=Path, default=PASTA / "relatorio-nuvem.md")
    parser.add_argument("--saida", type=Path, default=PASTA / "entrega-final-nuvem.pdf")
    args = parser.parse_args()

    html = montar_html(args.entrada.resolve())
    rodape = (
        "<div style='font-size:7pt;color:#627d98;width:100%;padding:0 14mm;"
        "display:flex;justify-content:space-between'>"
        "<span>Radar ENEM, Computação em Nuvem: entrega final (Equipe A)</span>"
        "<span>Página <span class='pageNumber'></span> de <span class='totalPages'></span></span>"
        "</div>"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(html)
    try:
        with sync_playwright() as p:
            navegador = p.chromium.launch()
            pagina = navegador.new_page()
            pagina.goto(Path(tmp.name).as_uri(), wait_until="networkidle")
            pagina.pdf(
                path=str(args.saida),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template="<span></span>",
                footer_template=rodape,
                margin={"top": "16mm", "bottom": "18mm", "left": "14mm", "right": "14mm"},
                tagged=True,
                outline=True,
            )
            navegador.close()
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    print(f"PDF gerado: {args.saida}")


if __name__ == "__main__":
    main()
