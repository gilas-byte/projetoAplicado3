"""Gera o PDF único da entrega de Computação em Nuvem a partir de relatorio-nuvem.md.

Markdown → HTML (markdown-it-py) → PDF (Chromium do Playwright), com a identidade visual
do pitch do Projeto Aplicado (navy, ciano, Poppins e Inter) e o cabeçalho do modelo de
relatório técnico do SENAI/SC. O texto vem só do .md: este script cuida da aparência.

O PDF tem três partes, montadas com pypdf:
1. capa (sem cabeçalho nem rodapé);
2. corpo, com sumário, cabeçalho e rodapé paginado. A numeração conta a capa, como no
   modelo SENAI/SC; a página de cada título do sumário é calculada numa primeira passagem e
   conferida na segunda;
3. as imagens são lidas do repositório e os links relativos viram links para o GitHub,
   para o PDF funcionar sozinho.

Uso, de qualquer pasta:
    python Computação-em-Nuvem/entrega-final/gerar_pdf.py
Requisitos: pip install markdown-it-py playwright pypdf && playwright install chromium
"""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import posixpath
import re
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import quote

from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parents[1]
IDENT = PASTA / "identidade"
FONTES = IDENT / "fontes"
REPO = "https://github.com/gilas-byte/projetoAplicado3/blob/main/"
URL_APP = "https://radarenem-projetoaplicado3-kirasapiens.replit.app"
URL_REPO = "https://github.com/gilas-byte/projetoAplicado3"

# Paleta do pitch.
# Geometria da página do corpo (mm): A4 com margem de 26 mm em cima e 17 mm embaixo.
A4_ALTURA = 297
CONTEUDO_TOPO = 26
CONTEUDO_BASE = 280
ALTURA_CAPTURA = 118  # altura máxima de um print (figure img.captura)
ALTURA_MINIMA = 66  # abaixo disso o print fica ilegível: melhor pular de página
FOLGA_FIGURA = 19  # margens da figura, moldura e legenda de uma linha

NAVY, NAVY2, CIANO, AMARELO = "#0B2152", "#061235", "#22D3EE", "#FBBF24"

FONTES_CSS = f"""
@font-face {{ font-family: 'Poppins'; font-weight: 600;
  src: url('{(FONTES / "Poppins-SemiBold.ttf").as_uri()}'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 700;
  src: url('{(FONTES / "Poppins-Bold.ttf").as_uri()}'); }}
@font-face {{ font-family: 'Poppins'; font-weight: 800;
  src: url('{(FONTES / "Poppins-ExtraBold.ttf").as_uri()}'); }}
@font-face {{ font-family: 'Inter'; font-weight: 100 900;
  src: url('{(FONTES / "Inter.ttf").as_uri()}'); }}
"""

CSS = FONTES_CSS + f"""
@page {{ size: A4; }}
* {{ box-sizing: border-box; }}
body {{ font-family: 'Inter', 'DejaVu Sans', Arial, sans-serif; font-size: 9.6pt;
       line-height: 1.5; color: #1E2A3B; margin: 0; }}
h1 {{ display: none; }}
h2, h3, .sumario h2 {{ font-family: 'Poppins', Arial, sans-serif; color: {NAVY}; }}
h2 {{ font-size: 15pt; font-weight: 700; margin: 18pt 0 8pt; padding-bottom: 4pt;
      border-bottom: 3px solid {CIANO}; break-after: avoid; }}
h2.bloco {{ border: none; margin: 0 0 12pt; padding: 16pt 18pt 14pt;
            background: linear-gradient(135deg, {NAVY2}, {NAVY}); color: #fff;
            border-radius: 8pt; border-left: 7pt solid {CIANO}; font-size: 17pt; }}
h2.bloco .kick {{ display: block; font-size: 8.5pt; letter-spacing: .18em; color: {CIANO};
                  font-weight: 600; margin-bottom: 2pt; }}
h3 {{ font-size: 11.5pt; font-weight: 700; margin: 16pt 0 6pt; padding: 6pt 10pt;
      background: #EEF5FB; border-left: 4pt solid {CIANO}; border-radius: 0 6pt 6pt 0;
      break-after: avoid; display: flex; align-items: center; gap: 8pt; }}
h3 .num {{ flex: none; display: inline-flex; align-items: center; justify-content: center;
           width: 20pt; height: 20pt; border-radius: 50%; background: {NAVY}; color: #fff;
           font-size: 9.5pt; font-weight: 700; }}
p, ul, ol {{ margin: 5pt 0; }}
li {{ margin: 2pt 0; }}
strong {{ color: {NAVY}; }}
a {{ color: #0A7EA4; text-decoration: none; }}
table {{ border-collapse: separate; border-spacing: 0; width: 100%; margin: 8pt 0;
         font-size: 8.3pt; line-height: 1.38; break-inside: auto; }}
tr {{ break-inside: avoid; }}
th, td {{ padding: 4pt 6pt; vertical-align: top; text-align: left;
          border-bottom: 1px solid #DCE6F1; }}
th {{ background: {NAVY}; color: #fff; font-family: 'Poppins', Arial, sans-serif;
      font-weight: 600; font-size: 8.2pt; }}
tbody tr:nth-child(even) td {{ background: #F4F8FC; }}
tbody tr:last-child td {{ border-bottom: 1.5px solid #C9D8E8; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: 8.1pt; background: #E6F7FB;
        color: {NAVY}; padding: 0 2.5pt; border-radius: 3pt; overflow-wrap: anywhere; }}
.ok {{ display: inline-block; background: #DCF5E7; color: #0B6B3A; font-weight: 700;
       border-radius: 8pt; padding: 0 6pt; font-size: 7.8pt; white-space: nowrap; }}
p.evid {{ background: #F1FAFD; border-left: 3pt solid {CIANO}; padding: 5pt 8pt;
          border-radius: 0 5pt 5pt 0; font-size: 8.8pt; }}
figure {{ margin: 10pt 0 12pt; break-inside: avoid; text-align: center; }}
figure img {{ display: block; margin: 0 auto; max-width: 100%; }}
figure img.captura {{ max-height: 118mm; width: auto; border: 1.5pt solid {CIANO};
                      border-radius: 6pt; }}
figure img.diagrama {{ width: 100%; max-height: 225mm; object-fit: contain; }}
figcaption {{ font-size: 8.2pt; color: #43546B; margin-top: 5pt; }}
figcaption b {{ color: {NAVY}; font-family: 'Poppins', Arial, sans-serif; font-weight: 600; }}
hr {{ display: none; }}
.sumario {{ break-after: page; }}
section.final {{ break-before: page; height: 252mm; display: flex; flex-direction: column;
                 break-inside: avoid; }}
section.final p {{ text-align: justify; }}
.logos-finais {{ margin-top: auto; padding: 8mm 0 6mm; display: flex; justify-content: center;
                 align-items: center; gap: 22mm; }}
.logos-finais img {{ height: 42mm; width: auto; border-radius: 4mm;
                     border: 1pt solid rgba(34,211,238,.55); }}
.sumario h2 {{ margin-top: 0; }}
.sumario .lin {{ display: flex; align-items: baseline; gap: 4pt; padding: 2.4pt 0;
                 font-size: 9.4pt; }}
.sumario .lin.n2 {{ font-family: 'Poppins', Arial, sans-serif; font-weight: 600;
                    color: {NAVY}; margin-top: 5pt; font-size: 10pt; }}
.sumario .lin.n3 {{ padding-left: 14pt; color: #2B3A50; }}
.sumario .lin .pontos {{ flex: 1; border-bottom: 1.2px dotted #9FB3C8; transform: translateY(-3pt); }}
.sumario .lin a {{ color: inherit; }}
"""

CAPA_CSS = FONTES_CSS + f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 210mm; height: 297mm; font-family: 'Inter', Arial, sans-serif; }}
.capa {{ width: 210mm; height: 297mm; padding: 16mm 16mm 14mm; color: #fff;
         background: linear-gradient(160deg, {NAVY2} 0%, {NAVY} 55%, #0A1C47 100%);
         display: flex; flex-direction: column; }}
.logos {{ display: flex; align-items: center; justify-content: space-between; }}
.logos img {{ height: 13mm; border-radius: 2mm; }}
.inst {{ margin-top: 12mm; font-family: 'Poppins', Arial, sans-serif; font-weight: 600;
         font-size: 10pt; letter-spacing: .04em; color: #DCE6F5; line-height: 1.5; }}
.kick {{ margin-top: 14mm; font-family: 'Poppins'; font-weight: 600; font-size: 10pt;
         letter-spacing: .2em; color: {CIANO}; }}
h1 {{ font-family: 'Poppins', Arial, sans-serif; font-weight: 800; font-size: 54pt;
      line-height: 1; margin-top: 3mm; }}
h1 span {{ color: {CIANO}; }}
.sub {{ margin-top: 5mm; font-size: 13pt; line-height: 1.45; color: #F4F7FF; max-width: 150mm; }}
.sub b {{ color: {AMARELO}; }}
.meio {{ display: flex; gap: 9mm; align-items: center; margin-top: 16mm; }}
.radar {{ width: 76mm; height: 53mm; object-fit: cover; border-radius: 4mm;
          border: 1.2mm solid rgba(34,211,238,.55); box-shadow: 0 0 9mm rgba(34,211,238,.35); }}
.cartao {{ flex: 1; background: rgba(13,36,86,.85); border: .5mm solid rgba(34,211,238,.6);
           border-radius: 4mm; padding: 5mm 6mm; font-size: 9.6pt; line-height: 1.55; }}
.cartao .r {{ display: flex; gap: 3mm; }}
.cartao .k {{ flex: none; width: 27mm; color: {CIANO}; font-weight: 600; }}
.cartao a {{ color: #fff; text-decoration: none; }}
.equipe {{ margin-top: 16mm; display: flex; gap: 4mm; }}
.pessoa {{ flex: 1; border: .5mm solid rgba(34,211,238,.6); border-radius: 3mm;
           padding: 3.5mm 4mm; background: rgba(13,36,86,.85); }}
.pessoa .n {{ font-family: 'Poppins'; font-weight: 700; font-size: 10.5pt; }}
.pessoa .c {{ font-size: 8.6pt; color: {CIANO}; margin-top: 1mm; line-height: 1.35; }}
.link {{ margin-top: 14mm; text-align: center; font-family: 'Poppins'; font-weight: 600;
         font-size: 11pt; color: {AMARELO}; }}
.link a {{ color: {AMARELO}; text-decoration: none; }}
.base {{ margin-top: auto; text-align: center; font-family: 'Poppins'; font-weight: 600;
         font-size: 10pt; letter-spacing: .08em; color: #DCE6F5; }}
"""


def _uri(nome: str) -> str:
    return (IDENT / nome).as_uri()


def html_capa() -> str:
    pessoas = [
        ("Samuel Silva de Rezende", "PO · hospedagem e operação no Replit"),
        ("Vinícius Joacir dos Anjos", "Camadas de dados, laboratórios e relatório"),
        ("Guilherme da Silva Anselmo", "Front-end e administração do repositório"),
    ]
    equipe = "".join(
        f"<div class='pessoa'><div class='n'>{n}</div><div class='c'>{c}</div></div>"
        for n, c in pessoas
    )
    return f"""<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>
<style>{CAPA_CSS}</style></head><body><div class='capa'>
<div class='logos'><img src='{_uri("kirasapiens.png")}' alt='KiraSapiens Neurotech'>
<img src='{_uri("unisenai.png")}' alt='UniSENAI'></div>
<div class='inst'>CENTRO UNIVERSITÁRIO SENAI SC · CAMPUS FLORIANÓPOLIS<br>
BACHARELADO EM CIÊNCIA DE DADOS E INTELIGÊNCIA ARTIFICIAL</div>
<div class='kick'>COMPUTAÇÃO EM NUVEM · ENTREGA FINAL</div>
<h1>Radar <span>ENEM</span></h1>
<p class='sub'>Checklist Unificado de Entrega Final: o ambiente que deixa o Radar ENEM
<b>disponível, seguro, observável e com custo controlado</b>.</p>
<div class='meio'><img class='radar' src='{_uri("radar-enem.jpg")}' alt='Logotipo do Radar ENEM'>
<div class='cartao'>
<div class='r'><span class='k'>Disciplina</span><span>Computação em Nuvem</span></div>
<div class='r'><span class='k'>Professor</span><span>Felipe Sovernigo</span></div>
<div class='r'><span class='k'>Avaliações</span><span>Av2 (Trabalho Prático Incremental) e Av3 (Portfólio EaD)</span></div>
<div class='r'><span class='k'>Equipe</span><span>Equipe G · KiraSapiens NeuroTech</span></div>
<div class='r'><span class='k'>Repositório</span><span><a href='{URL_REPO}'>github.com/gilas-byte/projetoAplicado3</a></span></div>
<div class='r'><span class='k'>Versão no ar</span><span>v1.0.1 (commit c212a7f)</span></div>
</div></div>
<div class='equipe'>{equipe}</div>
<div class='link'>Aplicação publicada: <a href='{URL_APP}'>radarenem-projetoaplicado3-kirasapiens.replit.app</a></div>
<div class='base'>FLORIANÓPOLIS – SC · DEZEMBRO DE 2026</div>
</div></body></html>"""


def _link_absoluto(href: str, base: str) -> str:
    """Link relativo ao .md vira link do GitHub; âncoras e URLs ficam como estão."""
    if re.match(r"^(https?:|mailto:|#)", href):
        return href
    caminho = posixpath.normpath(posixpath.join(base, href))
    return REPO + quote(caminho)


def _ancora(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def _chave(texto: str) -> str:
    """Forma comparável de um título, para achá-lo no texto extraído do PDF."""
    t = unicodedata.normalize("NFKC", texto)
    return re.sub(r"\s+", "", t).lower()


def montar_corpo(
    md_path: Path, paginas: dict[str, int] | None, alturas: dict[int, int] | None = None
) -> tuple[str, list, set[int]]:
    md = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable("table")
    tokens = md.parse(md_path.read_text(encoding="utf-8"))
    base = md_path.parent.relative_to(RAIZ).as_posix()
    titulos: list[tuple[int, str, str]] = []
    figura = 0
    capturas: set[int] = set()
    alturas = alturas or {}
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag in ("h2", "h3"):
            texto = tokens[i + 1].content
            anc = _ancora(texto)
            tok.attrSet("id", anc)
            titulos.append((int(tok.tag[1]), texto, anc))
            if tok.tag == "h2" and texto.startswith("Bloco"):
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

    # Cabeçalhos dos blocos: "Bloco 1: título" vira faixa com o rótulo em ciano.
    corpo = re.sub(
        r'<h2 id="([^"]+)" class="bloco">Bloco (\d+): (.*?)</h2>',
        r'<h2 id="\1" class="bloco"><span class="kick">BLOCO \2</span>\3</h2>',
        corpo,
    )
    # Itens do checklist: "Item 7. título" vira selo numerado.
    corpo = re.sub(
        r'<h3 id="([^"]+)">Item (\d+)\. (.*?)</h3>',
        r'<h3 id="\1"><span class="num">\2</span><span>\3</span></h3>',
        corpo,
    )
    corpo = corpo.replace("☑ Atendido", "<span class='ok'>Atendido</span>")
    corpo = corpo.replace("<p><strong>Evidências:</strong>", "<p class='evid'><strong>Evidências:</strong>")

    # Imagens isoladas num parágrafo viram figuras numeradas, com a legenda do texto alternativo.
    def _figura(m: re.Match) -> str:
        nonlocal figura
        figura += 1
        legenda = html_lib.unescape(m.group("alt"))
        img = m.group("img")
        if 'class="captura"' in img:
            capturas.add(figura)
            if figura in alturas:
                img = img.replace('class="captura"',
                                  f'class="captura" style="max-height:{alturas[figura]}mm"')
        return (f"<figure>{img}<figcaption><b>Figura {figura}.</b> "
                f"{html_lib.escape(legenda)}</figcaption></figure>")

    corpo = re.sub(r'<p>(?P<img><img src="[^"]+" alt="(?P<alt>[^"]*)"[^>]*>)</p>', _figura, corpo)

    # Considerações finais: página própria, com os logos da equipe e do produto no pé.
    inicio = corpo.find('<h2 id="consideracoes-finais"')
    if inicio >= 0:
        logos = (
            "<div class='logos-finais'>"
            f"<img src='{_uri('kirasapiens-neurotech.jpg')}' alt='KiraSapiens NeuroTech'>"
            f"<img src='{_uri('radar-enem.jpg')}' alt='Radar ENEM'></div>"
        )
        corpo = corpo[:inicio] + "<section class='final'>" + corpo[inicio:] + logos + "</section>"

    linhas = []
    for nivel, texto, anc in titulos:
        pag = str(paginas.get(anc, "")) if paginas else "00"
        rotulo = html_lib.escape(texto)
        linhas.append(
            f"<div class='lin n{nivel}'><a href='#{anc}'>{rotulo}</a>"
            f"<span class='pontos'></span><span>{pag}</span></div>"
        )
    sumario = "<div class='sumario'><h2>Sumário</h2>" + "".join(linhas) + "</div>"
    html = (
        "<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'>"
        f"<title>Computação em Nuvem: entrega final do Radar ENEM</title><style>{CSS}</style>"
        f"</head><body>{sumario}{corpo}</body></html>"
    )
    return html, titulos, capturas


def _cabecalho() -> str:
    logo = base64.b64encode((IDENT / "senai.png").read_bytes()).decode()
    cabecalho = (
        "<div style='width:100%;margin:0 16mm;padding:5mm 0 2mm;display:flex;align-items:center;"
        f"gap:4mm;border-bottom:1.5px solid {CIANO};font-family:Arial,sans-serif'>"
        f"<img src='data:image/png;base64,{logo}' style='height:8mm'>"
        "<div style='flex:1'><div style='font-size:9.5pt;font-weight:bold;color:#1F4E9A'>"
        "Relatório Técnico – Computação em Nuvem</div>"
        "<div style='font-size:7pt;color:#5B6B80'>Documento padronizado – SENAI/SC · "
        "Projeto Aplicado III</div></div>"
        f"<div style='font-size:7.5pt;color:{NAVY};font-weight:bold'>Equipe G · KiraSapiens NeuroTech</div>"
        "</div>"
    )
    return cabecalho


def _pdf(navegador, html: str, saida: Path, corpo: bool) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(html)
    try:
        pagina = navegador.new_page()
        pagina.goto(Path(tmp.name).as_uri(), wait_until="networkidle")
        if corpo:
            pagina.pdf(
                path=str(saida), format="A4", print_background=True,
                display_header_footer=True, header_template=_cabecalho(),
                footer_template="<span></span>",
                margin={"top": "26mm", "bottom": "17mm", "left": "16mm", "right": "16mm"},
                tagged=True, outline=True,
            )
        else:
            pagina.pdf(path=str(saida), format="A4", print_background=True,
                       margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        pagina.close()
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def _rodapes(navegador, total: int, saida: Path) -> None:
    """Uma página transparente por página do corpo, só com o rodapé.

    A numeração conta a capa (página 1), como no modelo SENAI/SC: o corpo começa na página 2.
    """
    paginas = "".join(
        "<div class='p'><div class='r'><span>Radar ENEM · Computação em Nuvem: entrega final "
        f"(Equipe KiraSapiens NeuroTech)</span><span>Página {n} de {total}</span></div></div>"
        for n in range(2, total + 1)
    )
    html = (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        "@page{size:A4;margin:0} *{margin:0;box-sizing:border-box} body{background:transparent}"
        ".p{width:210mm;height:297mm;position:relative;break-after:page}"
        ".r{position:absolute;left:16mm;right:16mm;bottom:8mm;padding-top:2mm;"
        "border-top:1px solid #C9D8E8;font-family:Arial,sans-serif;font-size:7pt;color:#5B6B80;"
        "display:flex;justify-content:space-between}"
        f"</style></head><body>{paginas}</body></html>"
    )
    _pdf(navegador, html, saida, corpo=False)


def _textos_por_pagina(pdf: Path) -> list[list[tuple[float, str]]]:
    """Posição vertical (mm a partir do topo) de cada trecho de texto da área de conteúdo."""
    mm = 72 / 25.4

    def mult(a: list, b: list) -> list:
        return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
                a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
                a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]]

    paginas = []
    for pagina in PdfReader(str(pdf)).pages:
        itens: list[tuple[float, str]] = []

        def visitante(texto, cm, tm, _fonte, _tamanho, itens=itens) -> None:
            if texto.strip():
                y = (A4_ALTURA * mm - mult(tm, cm)[5]) / mm
                if CONTEUDO_TOPO < y < CONTEUDO_BASE:
                    itens.append((y, texto.strip()))

        pagina.extract_text(visitor_text=visitante)
        paginas.append(itens)
    return paginas


def _figura_a_ajustar(
    pdf: Path, capturas: set[int], alturas: dict[int, int]
) -> tuple[int, int] | None:
    """Acha o primeiro print que pulou para a página seguinte deixando um vão grande.

    Um print com quebra proibida (break-inside: avoid) que não cabe no fim da página vai
    inteiro para a próxima e deixa o resto da página em branco. Quando o vão comporta o print
    numa altura ainda legível (ALTURA_MINIMA), devolve a altura que o faz caber.
    """
    paginas = _textos_por_pagina(pdf)
    for q in range(1, len(paginas)):
        if not paginas[q] or not paginas[q - 1]:
            continue
        topo = min(y for y, _ in paginas[q])
        primeira_linha = " ".join(t for y, t in sorted(paginas[q]) if y - topo < 1.5)
        achado = re.search(r"Figura (\d+)\.", primeira_linha)
        if not achado or int(achado.group(1)) not in capturas:
            continue
        n = int(achado.group(1))
        livre = CONTEUDO_BASE - max(y for y, _ in paginas[q - 1]) - FOLGA_FIGURA
        altura = int(min(livre, alturas.get(n, ALTURA_CAPTURA) - 1))
        if altura >= ALTURA_MINIMA:
            return n, altura
    return None


def _paginas_dos_titulos(pdf: Path, titulos: list) -> dict[str, int]:
    textos = [_chave(p.extract_text() or "") for p in PdfReader(str(pdf)).pages]
    paginas: dict[str, int] = {}
    inicio = 1  # a página 1 é o sumário
    for _, texto, anc in titulos:
        alvo = _chave(re.sub(r"^Bloco (\d+): ", r"BLOCO \1", re.sub(r"^Item (\d+)\. ", r"\1", texto)))
        alvo = alvo.replace("`", "")
        for n in range(inicio, len(textos)):
            if alvo[:40] in textos[n]:
                paginas[anc] = n + 2  # +1 da contagem a partir de 1, +1 da capa
                inicio = n
                break
        else:
            raise SystemExit(f"Título não encontrado no PDF: {texto}")
    return paginas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--entrada", type=Path, default=PASTA / "relatorio-nuvem.md")
    parser.add_argument("--saida", type=Path, default=PASTA / "entrega-final-nuvem.pdf")
    args = parser.parse_args()
    entrada = args.entrada.resolve()

    with tempfile.TemporaryDirectory() as tmpdir, sync_playwright() as p:
        tmp = Path(tmpdir)
        navegador = p.chromium.launch()
        _pdf(navegador, html_capa(), tmp / "capa.pdf", corpo=False)
        # 1ª passagem: descobre a página de cada título (o sumário ocupa o mesmo espaço) e
        # reduz, um de cada vez, os prints que pulariam de página deixando um vão grande.
        alturas: dict[int, int] = {}
        for _ in range(20):
            html, titulos, capturas = montar_corpo(entrada, None, alturas)
            _pdf(navegador, html, tmp / "corpo1.pdf", corpo=True)
            ajuste = _figura_a_ajustar(tmp / "corpo1.pdf", capturas, alturas)
            if ajuste is None:
                break
            alturas[ajuste[0]] = ajuste[1]
        if alturas:
            print("Prints reduzidos para caber na página (figura: altura em mm):", alturas)
        paginas = _paginas_dos_titulos(tmp / "corpo1.pdf", titulos)
        # 2ª passagem: sumário com as páginas certas, conferido de novo.
        html, _, _ = montar_corpo(entrada, paginas, alturas)
        _pdf(navegador, html, tmp / "corpo.pdf", corpo=True)
        if _paginas_dos_titulos(tmp / "corpo.pdf", titulos) != paginas:
            raise SystemExit("A paginação mudou entre as passagens; rode de novo.")
        corpo = PdfReader(str(tmp / "corpo.pdf"))
        _rodapes(navegador, len(corpo.pages) + 1, tmp / "rodapes.pdf")
        navegador.close()

        rodapes = PdfReader(str(tmp / "rodapes.pdf"))
        if len(rodapes.pages) != len(corpo.pages):
            raise SystemExit("Número de rodapés diferente do número de páginas do corpo.")
        # clone_from mantém a marcação de acessibilidade (Tagged) e o idioma (pt-BR) do corpo,
        # que o append perdia; e funciona com o pypdf 6 e o 7.
        saida = PdfWriter(clone_from=corpo)
        for pagina, rodape in zip(saida.pages, rodapes.pages, strict=True):
            pagina.merge_page(rodape)
        saida.insert_page(PdfReader(str(tmp / "capa.pdf")).pages[0], 0)
        saida.add_metadata({"/Title": "Computação em Nuvem: entrega final do Radar ENEM",
                            "/Author": "Equipe KiraSapiens NeuroTech (Radar ENEM)"})
        with open(args.saida, "wb") as f:
            saida.write(f)
    print(f"PDF gerado: {args.saida} ({len(PdfReader(str(args.saida)).pages)} páginas)")


if __name__ == "__main__":
    main()
