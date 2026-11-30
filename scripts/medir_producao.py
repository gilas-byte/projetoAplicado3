#!/usr/bin/env python3
"""Mede pelo navegador o tempo de resposta do app publicado (issue #43, tarefas B e F).

Abre o link público num Chromium sem janela (Playwright) e repete N vezes, cada vez
numa sessão nova, duas consultas:

- representativa (item 9 do checklist): Recorte territorial, Matemática, edição
  2022, nota 650, UF fixa (SC por padrão). É a rota mais pesada e a que mais muda
  com o st.cache_resource da v1.0;
- controle: página inicial, Matemática, edição 2022, nota 650. O resultado
  esperado é 81,4% (relatório da AV6, seção 4.3) e confere que a página respondeu
  certo, não só que respondeu. Na consulta territorial, a coluna Brasil tem de
  mostrar o mesmo 81,4%.

Em cada execução são medidos:

1. carga: do início da navegação até a última mudança no conteúdo da página antes
   de o formulário ficar utilizável (botão visível e o app sem execução em andamento);
2. resultado: do clique no botão até o primeiro percentual aparecer no bloco de
   resultado;
3. completo: do clique até a última mudança no conteúdo, com o app já parado
   (gráficos desenhados);
4. o valor exibido, comparado com o esperado.

Os três tempos são medidos dentro do navegador (performance.now): o resultado é
conferido a cada quadro e as mudanças no conteúdo, por um MutationObserver. O
indicador de execução do Streamlit não entra na conta, porque fica na tela um tempo
variável depois de a página terminar.

A primeira execução de cada consulta sai separada das seguintes: o processo pode
ter acabado de acordar e o cache estar frio. p50 e p95 usam a mesma regra de
scripts/checar_saude.py; com 4 execuções seguintes, o p95 é o maior valor.

O tempo é o que o usuário vê: rede, servidor e desenho da página. Rodar de fora do
Replit (computador da equipe ou GitHub Actions), que é o acesso externo pedido no
checklist.

Privacidade (R6): o script só digita notas fictícias e grava só os tempos, o texto
do rodapé (versão no ar) e uma captura do resultado de cada consulta.

Requer o Playwright, que não está no requirements.txt para não pesar no Replit:
  pip install playwright && playwright install chromium

Uso:
  python scripts/medir_producao.py                       # mede e mostra o JSON
  python scripts/medir_producao.py --gravar              # grava producao-antes-AAAA-MM-DD.json
  python scripts/medir_producao.py --rotulo depois --gravar
  python scripts/medir_producao.py http://localhost:8501 --vezes 3 --mostrar
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "deploy" / "medicoes"
URL_PUBLICA = "https://radarenem-projetoaplicado3-kirasapiens.replit.app"
QUIETO_MS = 1000  # silêncio no conteúdo que conta como "página pronta"

# Percentual como o app escreve: "81,4%" (vírgula) ou "81.4%" (st.metric da página
# inicial até a v1.0). "acima de"/"abaixo de" aparecem quando o valor fica em limite.
PERCENTUAL = re.compile(r"(\d{1,3}[,.]\d)\s*%")

# Roda antes de qualquer script da página: guarda o instante (performance.now, contado do
# início da navegação) da última mudança no conteúdo (stMain). Mudanças no cabeçalho, como
# a animação do indicador de execução, não contam.
JS_OBSERVAR = """
window.__radarUltima = 0;
new MutationObserver((registros) => {
    for (const r of registros) {
        const alvo = r.target.nodeType === 1 ? r.target : r.target.parentElement;
        if (alvo && alvo.closest('[data-testid="stMain"]')) {
            window.__radarUltima = performance.now();
            return;
        }
    }
}).observe(document, {subtree: true, childList: true, characterData: true, attributes: true});
"""

# Ocioso = sem o indicador de execução no topo (stStatusWidget, que no Streamlit 1.66 só
# existe enquanto o script roda ou a conexão cai) e sem elemento marcado como desatualizado
# (data-stale). Serve só para saber quando parar de esperar: o indicador fica na tela um
# tempo variável depois do fim, então os tempos usam a última mudança no conteúdo.
JS_OCIOSO = """() => !document.querySelector('[data-testid="stStatusWidget"]')
    && !document.querySelector('[data-stale="true"]')"""

JS_MARCAR_CLIQUE = """() => {
    window.__radarClique = null;
    document.addEventListener('click', () => { window.__radarClique = performance.now(); },
                              {capture: true, once: true});
}"""

JS_ESPERAR_RESULTADO = """() => {
    if (window.__radarClique === null) return false;
    const bloco = document.querySelector('.st-key-resultado');
    if (!bloco || !/\\d{1,3}[,.]\\d\\s*%/.test(bloco.innerText)) return false;
    return performance.now() - window.__radarClique;
}"""


@dataclass(frozen=True)
class Consulta:
    nome: str
    descricao: str
    caminho: str
    botao: str
    ano: int
    area: str
    nota: float
    esperado: str
    uf: str | None = None


def consultas(uf: str) -> list[Consulta]:
    return [
        Consulta("territorial", "Recorte territorial (consulta representativa, item 9)",
                 "/Recorte_territorial", "Comparar", 2022, "Matemática", 650.0, "81,4", uf),
        Consulta("inicio", "Página inicial (consulta de controle)",
                 "/", "Ver minha posição", 2022, "Matemática", 650.0, "81,4"),
    ]


def resumir(tempos: list[float]) -> dict:
    """p50, p95 e máximo, com a regra de scripts/checar_saude.py."""
    if not tempos:
        return {"execucoes": 0}
    ordenados = sorted(tempos)
    p = lambda q: ordenados[min(len(ordenados) - 1, int(q * len(ordenados)))]  # noqa: E731
    return {"execucoes": len(ordenados), "p50_ms": round(p(0.5), 1), "p95_ms": round(p(0.95), 1),
            "max_ms": round(ordenados[-1], 1)}


def esperar_ocioso(pagina, tempo_limite_ms: float) -> None:
    """Espera o app parar e o conteúdo ficar QUIETO_MS sem mudar.

    Os gráficos Plotly continuam se desenhando depois que o indicador de execução some
    (até cerca de 1,5 s depois do clique, na página inicial); sem o silêncio, o tempo
    "completo" dependeria de qual dos dois terminasse antes.
    """
    # Um intervalo antes, para a execução disparada pela última ação já ter começado.
    pagina.wait_for_timeout(150)
    pagina.wait_for_function(
        f"() => ({JS_OCIOSO})() && performance.now() - window.__radarUltima > {QUIETO_MS}",
        timeout=tempo_limite_ms, polling=100)


def escolher(pagina, rotulo: str, opcao: str, tempo_limite_ms: float) -> None:
    """Seleciona uma opção num st.selectbox pelo rótulo do campo (aria-label) e pelo início da opção.

    O CSS do app põe os rótulos em maiúsculas, então o texto visível não serve para localizar
    o campo; o aria-label mantém o texto original. A lista de opções é virtualizada (só as
    primeiras ficam no DOM), por isso o texto é digitado antes, para filtrar a lista.
    """
    campo = pagina.get_by_label(rotulo)
    campo.click()
    campo.press_sequentially(opcao)
    padrao = re.compile(rf"^{re.escape(opcao)}(\s|$)")
    pagina.get_by_role("option", name=padrao).first.click(timeout=tempo_limite_ms)


def valor_exibido(pagina, consulta: Consulta) -> str | None:
    bloco = pagina.locator(".st-key-resultado")
    if consulta.uf:
        # Coluna Brasil do st.metric: tem de bater com a página inicial.
        texto = bloco.get_by_test_id("stMetric").filter(has_text="Brasil").first.inner_text()
    else:
        texto = bloco.inner_text()
    achado = PERCENTUAL.search(texto)
    return achado.group(1).replace(".", ",") if achado else None


def executar(navegador, base: str, consulta: Consulta, tempo_limite_ms: float,
             captura: Path | None) -> dict:
    contexto = navegador.new_context(viewport={"width": 1280, "height": 900}, locale="pt-BR")
    contexto.add_init_script(JS_OBSERVAR)
    pagina = contexto.new_page()
    pagina.set_default_timeout(tempo_limite_ms)
    saida: dict = {"inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    try:
        pagina.goto(base + consulta.caminho, wait_until="commit")
        botao = pagina.get_by_test_id("stBaseButton-primaryFormSubmit").filter(has_text=consulta.botao)
        botao.wait_for(state="visible")
        esperar_ocioso(pagina, tempo_limite_ms)
        saida["carga_ms"] = round(pagina.evaluate("window.__radarUltima"), 1)

        escolher(pagina, "Edição de comparação", str(consulta.ano), tempo_limite_ms)
        esperar_ocioso(pagina, tempo_limite_ms)
        if consulta.uf:
            escolher(pagina, "Em qual UF você fez a prova?", consulta.uf, tempo_limite_ms)
        campo = pagina.get_by_label(consulta.area, exact=True)
        campo.fill(f"{consulta.nota:.1f}")
        campo.press("Tab")

        pagina.evaluate(JS_MARCAR_CLIQUE)
        botao.click()
        resultado = pagina.wait_for_function(JS_ESPERAR_RESULTADO, timeout=tempo_limite_ms, polling="raf")
        saida["resultado_ms"] = round(resultado.json_value(), 1)
        esperar_ocioso(pagina, tempo_limite_ms)
        saida["completo_ms"] = round(pagina.evaluate("window.__radarUltima - window.__radarClique"), 1)

        saida["valor_exibido"] = valor_exibido(pagina, consulta)
        saida["confere"] = saida["valor_exibido"] == consulta.esperado
        rodape = pagina.locator(".r-rodape")
        saida["rodape"] = rodape.first.inner_text().strip() if rodape.count() else None
        if captura is not None:
            # O Streamlit rola o conteúdo dentro de stMain, e o full_page só pega a janela.
            # A janela cresce até caber a página inteira (só depois de medir).
            altura = pagina.evaluate(
                "Math.max(...[...document.querySelectorAll('[data-testid=stMain], "
                "[data-testid=stAppViewContainer]')].map(e => e.scrollHeight), 900)")
            pagina.set_viewport_size({"width": 1280, "height": min(int(altura) + 40, 8000)})
            pagina.wait_for_timeout(1500)
            pagina.screenshot(path=str(captura))
            saida["captura"] = str(captura.relative_to(RAIZ))
    except Exception as erro:  # noqa: BLE001 - a execução falha, a medição continua
        saida["erro"] = f"{type(erro).__name__}: {str(erro).splitlines()[0]}"
        saida["confere"] = False
    finally:
        contexto.close()
    return saida


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", nargs="?", default=URL_PUBLICA, help="endereço do app, sem barra no fim")
    parser.add_argument("--vezes", type=int, default=5, help="execuções por consulta (padrão: 5)")
    parser.add_argument("--uf", default="SC", help="UF da consulta territorial (padrão: SC)")
    parser.add_argument("--rotulo", default="antes", help="antes ou depois (entra no nome do arquivo)")
    parser.add_argument("--origem", default="computador da equipe, fora do Replit",
                        help="de onde a medição foi feita (vai para o JSON)")
    parser.add_argument("--intervalo", type=float, default=2.0, help="segundos entre execuções")
    parser.add_argument("--tempo-limite", type=float, default=120.0, help="segundos por etapa")
    parser.add_argument("--gravar", action="store_true", help="grava JSON e capturas em docs/deploy/medicoes/")
    parser.add_argument("--mostrar", action="store_true", help="abre o navegador com janela (depuração)")
    args = parser.parse_args()
    if args.vezes < 2:
        parser.error("--vezes precisa ser pelo menos 2 (a primeira execução sai separada)")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright ausente: pip install playwright && playwright install chromium", file=sys.stderr)
        return 1

    base = args.url.rstrip("/")
    data = datetime.now().strftime("%Y-%m-%d")
    prefixo = f"producao-{args.rotulo}-{data}"
    if args.gravar and (SAIDA / f"{prefixo}.json").exists():
        prefixo += datetime.now().strftime("-%H%M")
    tempo_limite_ms = args.tempo_limite * 1000

    resultado: dict = {
        "url": base,
        "rotulo": args.rotulo,
        "medido_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "ambiente": {
            "origem": args.origem,
            "sistema": platform.platform(terse=True),
            "cpus": os.cpu_count(),
            "python": platform.python_version(),
            "playwright": metadata.version("playwright"),
        },
        "consultas": {},
    }
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=not args.mostrar)
        resultado["ambiente"]["navegador"] = f"Chromium {navegador.version}"
        for consulta in consultas(args.uf.upper()):
            execucoes = []
            for i in range(args.vezes):
                ultima = i == args.vezes - 1
                captura = SAIDA / f"{prefixo}-{consulta.nome}.png" if args.gravar and ultima else None
                if captura is not None:
                    SAIDA.mkdir(parents=True, exist_ok=True)
                execucao = {"execucao": i + 1, **executar(navegador, base, consulta, tempo_limite_ms, captura)}
                execucoes.append(execucao)
                situacao = execucao.get("erro") or (
                    f"carga {execucao['carga_ms']:.0f} ms, resultado {execucao['resultado_ms']:.0f} ms, "
                    f"completo {execucao['completo_ms']:.0f} ms, valor {execucao['valor_exibido']}")
                print(f"[{consulta.nome} {i + 1}/{args.vezes}] {situacao}", file=sys.stderr)
                if not ultima:
                    time.sleep(args.intervalo)
            seguintes = [e for e in execucoes[1:] if "erro" not in e]
            resultado["consultas"][consulta.nome] = {
                "descricao": consulta.descricao,
                "entrada": {"edicao": consulta.ano, "area": consulta.area, "nota": consulta.nota,
                            **({"uf": consulta.uf} if consulta.uf else {})},
                "esperado": f"{consulta.esperado}%",
                "primeira_execucao": {k: execucoes[0].get(k) for k in
                                      ("carga_ms", "resultado_ms", "completo_ms", "erro") if k in execucoes[0]},
                "seguintes": {campo: resumir([e[f"{campo}_ms"] for e in seguintes])
                              for campo in ("carga", "resultado", "completo")},
                "falhas": sum(1 for e in execucoes if "erro" in e),
                "todas_conferem": all(e["confere"] for e in execucoes),
                "execucoes": execucoes,
            }
        navegador.close()

    rodapes = {e.get("rodape") for c in resultado["consultas"].values() for e in c["execucoes"]} - {None}
    resultado["versao_no_ar"] = sorted(rodapes)[0] if len(rodapes) == 1 else sorted(rodapes)
    resultado["terminado_em_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    texto = json.dumps(resultado, ensure_ascii=False, indent=2)
    print(texto)
    if args.gravar:
        arquivo = SAIDA / f"{prefixo}.json"
        arquivo.write_text(texto + "\n", encoding="utf-8")
        print(f"Gravado em {arquivo.relative_to(RAIZ)}", file=sys.stderr)
    ok = all(c["todas_conferem"] and not c["falhas"] for c in resultado["consultas"].values())
    if not ok:
        print("ATENÇÃO: execução com falha ou valor diferente do esperado (veja o JSON).", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
