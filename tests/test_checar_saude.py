"""Testes do monitor externo (scripts/checar_saude.py), com a rede simulada.

Nenhum teste acessa a internet: urllib.request.urlopen é substituído por respostas
falsas. Cobrem o código de saída (0, 1 ou 2) e a separação entre artefato protegido,
exposto e sondagem inconclusiva.
"""
from __future__ import annotations

import io
import sys
import unittest
import urllib.error
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import checar_saude as cs  # noqa: E402

BASE = "https://exemplo.invalid"


class Resposta:
    """Resposta HTTP falsa, usada como gerenciador de contexto, como a do urlopen."""

    def __init__(self, status: int = 200, corpo: bytes = b"<html>pagina do streamlit</html>"):
        self.status = status
        self._corpo = corpo

    def read(self, n: int = -1) -> bytes:
        return self._corpo if n < 0 else self._corpo[:n]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def rede(saude="ok", pagina="ok", sondagem="protegido"):
    """Monta um urlopen falso. Cada parte pode ser "ok", "erro_http", "sem_resposta"
    (saúde e página) ou "protegido", "exposto", "erro_http" (404), "recusado_400", "erro_5xx",
    "limite_429", "tempo_408", "bloqueia_python", "sem_resposta" (sondagem)."""

    def urlopen(requisicao, timeout=None):
        url = requisicao.full_url if hasattr(requisicao, "full_url") else requisicao
        caminho = url[len(BASE):]
        if caminho == "/_stcore/health":
            modo = saude
        elif caminho == "/":
            modo = pagina
        else:
            modo = sondagem
        if modo == "sem_resposta":
            raise urllib.error.URLError("conexão recusada")
        if modo == "erro_http":
            raise urllib.error.HTTPError(url, 503 if caminho in ("/", "/_stcore/health") else 404,
                                         "erro", {}, None)
        if modo == "erro_5xx":
            raise urllib.error.HTTPError(url, 502, "Bad Gateway", {}, None)
        if modo == "recusado_400":
            raise urllib.error.HTTPError(url, 400, "Bad Request", {}, None)
        if modo == "limite_429":
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, None)
        if modo == "tempo_408":
            raise urllib.error.HTTPError(url, 408, "Request Timeout", {}, None)
        if modo == "bloqueia_python" and requisicao.get_header("User-agent", "").startswith("Python-urllib"):
            raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
        if modo == "bloqueia_python" and "dist_exata" in caminho:
            return Resposta(200, b"PAR1" + b"\x00" * 16)
        if modo == "exposto" and "dist_exata" in caminho:
            return Resposta(200, b"PAR1" + b"\x00" * 16)
        return Resposta(200)

    return urlopen


def executar(**cenario) -> tuple[int, str]:
    saida = io.StringIO()
    argv = ["checar_saude.py", BASE, "--vezes", "2", "--intervalo", "0", "--tempo-limite", "1"]
    with mock.patch.object(cs.urllib.request, "urlopen", side_effect=rede(**cenario)), \
            mock.patch.object(sys, "argv", argv), mock.patch.object(cs.time, "sleep"), redirect_stdout(saida):
        codigo = cs.main()
    return codigo, saida.getvalue()


class TestCodigoDeSaida(unittest.TestCase):
    def test_tudo_ok_sai_com_zero(self):
        codigo, texto = executar()
        self.assertEqual(codigo, 0)
        self.assertIn('"privacidade": "protegido"', texto)
        self.assertIn('"artefatos_expostos": []', texto)

    def test_falha_da_saude_sai_com_um(self):
        self.assertEqual(executar(saude="erro_http")[0], 1)
        self.assertEqual(executar(saude="sem_resposta")[0], 1)

    def test_falha_da_pagina_inicial_sai_com_um(self):
        # Antes da v1.0.1 o monitor ignorava a página inicial e saía com 0 neste caso.
        codigo, texto = executar(pagina="erro_http")
        self.assertEqual(codigo, 1)
        self.assertIn("a página inicial falhou", texto)
        self.assertEqual(executar(pagina="sem_resposta")[0], 1)

    def test_saude_e_pagina_falhando_saem_com_um(self):
        self.assertEqual(executar(saude="erro_http", pagina="erro_http")[0], 1)

    def test_artefato_exposto_sai_com_dois(self):
        codigo, texto = executar(sondagem="exposto")
        self.assertEqual(codigo, 2)
        self.assertIn("FALHA DE PRIVACIDADE", texto)
        self.assertIn('"privacidade": "exposto"', texto)

    def test_exposicao_tem_prioridade_sobre_falha_da_pagina(self):
        self.assertEqual(executar(pagina="erro_http", sondagem="exposto")[0], 2)

    def test_sondagem_sem_resposta_e_inconclusiva_e_falha(self):
        # Antes da v1.0.1 um erro de rede na sondagem valia como "nada exposto".
        codigo, texto = executar(sondagem="sem_resposta")
        self.assertEqual(codigo, 1)
        self.assertIn('"privacidade": "inconclusivo"', texto)
        self.assertIn("SONDAGEM INCONCLUSIVA", texto)

    def test_5xx_na_sondagem_e_inconclusivo(self):
        # App caído logo depois da checagem de saúde: o Replit responde 502 às sondagens, e
        # nada foi conferido (revisão do PR #46). Antes, contava como protegido.
        codigo, texto = executar(sondagem="erro_5xx")
        self.assertEqual(codigo, 1)
        self.assertIn('"privacidade": "inconclusivo"', texto)

    def test_429_e_408_na_sondagem_sao_inconclusivos(self):
        # Limite de requisições ou tempo esgotado na borda: o servidor nem examinou o
        # caminho, então nada foi conferido (revisão do PR #46).
        for modo in ("limite_429", "tempo_408"):
            codigo, texto = executar(sondagem=modo)
            self.assertEqual(codigo, 1, modo)
            self.assertIn('"privacidade": "inconclusivo"', texto)
            self.assertIn("SONDAGEM INCONCLUSIVA", texto)

    def test_sondagem_usa_o_mesmo_user_agent_da_saude(self):
        # Um firewall que bloqueie só o agente "Python-urllib" não pode esconder um Parquet
        # exposto: com o User-Agent próprio, a sondagem chega ao arquivo e acusa a exposição.
        codigo, texto = executar(sondagem="bloqueia_python")
        self.assertEqual(codigo, 2)
        self.assertIn("FALHA DE PRIVACIDADE", texto)

    def test_exposto_e_inconclusivo_aparecem_juntos_no_resumo(self):
        def urlopen(requisicao, timeout=None):
            url = requisicao.full_url
            if url.endswith(("/_stcore/health", "/")):
                return Resposta(200)
            if "dist_exata" in url:
                return Resposta(200, b"PAR1")
            raise urllib.error.URLError("sem resposta")
        saida = io.StringIO()
        argv = ["checar_saude.py", BASE, "--vezes", "1", "--intervalo", "0"]
        with mock.patch.object(cs.urllib.request, "urlopen", side_effect=urlopen), \
                mock.patch.object(sys, "argv", argv), redirect_stdout(saida):
            codigo = cs.main()
        self.assertEqual(codigo, 2)
        self.assertIn("FALHA DE PRIVACIDADE", saida.getvalue())
        self.assertIn("SONDAGEM INCONCLUSIVA", saida.getvalue())

    def test_400_na_sondagem_conta_como_protegido(self):
        # O Streamlit recusa caminhos com ".." com 400: resposta do servidor, nada entregue.
        codigo, texto = executar(sondagem="recusado_400")
        self.assertEqual(codigo, 0)
        self.assertIn('"privacidade": "protegido"', texto)

    def test_erro_http_na_sondagem_conta_como_protegido(self):
        # 404 ou 403 é resposta do servidor sem entregar o arquivo: protegido.
        codigo, texto = executar(sondagem="erro_http")
        self.assertEqual(codigo, 0)
        self.assertIn('"privacidade": "protegido"', texto)


class TestSondagem(unittest.TestCase):
    def test_separa_exposto_e_inconclusivo(self):
        with mock.patch.object(cs.urllib.request, "urlopen", side_effect=rede(sondagem="exposto")):
            resultado = cs.sondar_artefatos(BASE, 1)
        self.assertTrue(resultado["expostos"])
        self.assertTrue(all("dist_exata" in c for c in resultado["expostos"]))
        self.assertEqual(resultado["inconclusivos"], [])

    def test_codigo_de_saida_direto(self):
        ok = {"falhas": 0}
        base = {"saude": ok, "pagina_inicial": ok, "artefatos_expostos": [], "sondagens_inconclusivas": []}
        self.assertEqual(cs.codigo_de_saida(base), 0)
        self.assertEqual(cs.codigo_de_saida({**base, "pagina_inicial": {"falhas": 1}}), 1)
        self.assertEqual(cs.codigo_de_saida({**base, "sondagens_inconclusivas": ["/x"]}), 1)
        self.assertEqual(cs.codigo_de_saida({**base, "artefatos_expostos": ["/x"]}), 2)


if __name__ == "__main__":
    unittest.main()
