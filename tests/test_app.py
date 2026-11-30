"""Teste do app com um artefato ANALYTICS sintetico (sem microdados).

  ./.venv/bin/python -m unittest discover tests
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

from estatistica import faixas, construir_acumulada  # noqa: E402

try:
    from streamlit.testing.v1 import AppTest
except ImportError:  # pragma: no cover
    AppTest = None


@unittest.skipIf(AppTest is None, "streamlit nao instalado")
class TestApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        arquivo = Path(cls.tmp.name) / "dist_notas.parquet"
        # 1000 participantes por nota inteira de 300 a 799: percentil conhecido.
        linhas = []
        for area in ["cn", "ch", "lc", "mt"]:
            f = faixas([(float(n), 1000) for n in range(300, 800)])
            linhas += [(2022, area, a, b, n) for a, b, n in f]
        con = duckdb.connect()
        con.execute("CREATE TABLE d (ano BIGINT, area VARCHAR, nota_min DOUBLE, nota_max DOUBLE, n BIGINT)")
        con.executemany("INSERT INTO d VALUES (?, ?, ?, ?, ?)", linhas)
        con.execute(f"COPY d TO '{arquivo}' (FORMAT parquet)")
        exatas = []
        for area in ["cn", "ch", "lc", "mt"]:
            exatas += [(2022, area, nota, n, abaixo) for nota, n, abaixo in
                       construir_acumulada([(float(n), 1000) for n in range(300, 800)])]
        con.execute("CREATE TABLE e (ano BIGINT, area VARCHAR, nota DOUBLE, n BIGINT, abaixo BIGINT)")
        con.executemany("INSERT INTO e VALUES (?, ?, ?, ?, ?)", exatas)
        arquivo_exato = Path(cls.tmp.name) / "dist_exata.parquet"
        con.execute(f"COPY e TO '{arquivo_exato}' (FORMAT parquet)")
        con.close()
        os.environ["RADAR_DIST_NOTAS"] = str(arquivo)
        os.environ["RADAR_DIST_EXATA"] = str(arquivo_exato)

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("RADAR_DIST_NOTAS", None)
        os.environ.pop("RADAR_DIST_EXATA", None)
        cls.tmp.cleanup()

    def abrir(self) -> AppTest:
        at = AppTest.from_file(str(RAIZ / "app" / "app.py"), default_timeout=30)
        at.run()
        self.assertFalse(at.exception)
        return at

    @staticmethod
    def campo(at: AppTest, rotulo: str):
        return next(c for c in at.number_input if c.label == rotulo)

    def test_percentil_da_nota_informada(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(550.0)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual([m.label for m in at.metric], ["Matemática"])
        # 250 notas abaixo de 550 e metade do empate: (250 + 0,5) / 500.
        self.assertEqual(at.metric[0].delta, "acima de 50,1% dos participantes")  # vírgula, como no resto do app

    def test_area_sem_dados_vira_grupo_insuficiente(self):
        at = self.abrir()
        self.campo(at, "Redação").set_value(600.0)  # nao existe no artefato
        at.button[0].click().run()
        self.assertIn("grupo insuficiente", at.info[0].value)

    def test_sem_nota_pede_ao_menos_uma(self):
        at = self.abrir()
        at.button[0].click().run()
        self.assertIn("ao menos uma nota", at.warning[0].value)

    def test_visao_simples_ao_lado_da_tecnica(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(550.0)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertEqual([aba.label for aba in at.tabs], ["Visão simples", "Visão técnica"])
        texto = " ".join(m.value for m in at.tabs[0].markdown)
        self.assertIn("Sua nota ficou acima de 50,1% dos participantes: cerca de 50 em cada 100. "
                      "Quem tirou a mesma nota conta pela metade.", texto)

    def test_quartis_e_caixa_protegida(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(550.0)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        # 500 notas inteiras de 300 a 799, 1000 pessoas cada: Q1 = 424, mediana = 549,
        # Q3 = 674, P5 = 324 e P95 = 774 (menor nota com ao menos p · N nela ou abaixo).
        texto = " ".join(c.value for c in at.caption)
        self.assertIn("entre 424,0 e 674,0", texto)
        self.assertIn("mediana foi 549,0", texto)
        self.assertIn("entre 324,0 e 774,0", texto)
        self.assertIn("percentis 5 a 95", texto)

    def test_visao_tecnica_mostra_media_desvio_e_z(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(550.0)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        tabela = at.dataframe[0].value
        # 500 notas inteiras de 300 a 799, 1000 pessoas cada: média 549,5, mediana 549,
        # desvio populacional sqrt((500² − 1) / 12) = 144,34; Z de 550 = 0,5 / 144,34 = +0,00.
        self.assertEqual(list(tabela.columns),
                         ["Área", "Participantes", "Média", "Mediana", "Desvio-padrão", "Z da sua nota"])
        linha = tabela.iloc[0].tolist()
        self.assertEqual(linha, ["Matemática", "500.000", "549,5", "549,0", "144,3", "+0,00"])

    def test_z_score_com_nota_afastada_da_media(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(700.0)
        at.button[0].click().run()
        # (700 − 549,5) / 144,34 = +1,04
        self.assertEqual(at.dataframe[0].value.iloc[0]["Z da sua nota"], "+1,04")

    def test_z_levemente_negativo_nao_aparece_como_menos_zero(self):
        # (549,4 − 549,5) / 144,34 ≈ −0,0007: arredonda para 0,00, sem o sinal de menos.
        at = self.abrir()
        self.campo(at, "Matemática").set_value(549.4)
        at.button[0].click().run()
        self.assertEqual(at.dataframe[0].value.iloc[0]["Z da sua nota"], "+0,00")

    def test_redacao_fora_dos_multiplos_de_20_e_recusada(self):
        at = self.abrir()
        self.campo(at, "Redação").set_value(750.0)
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertIn("múltipla de 20", at.error[0].value)
        self.assertEqual(len(at.metric), 0)

    def test_objetiva_com_duas_casas_decimais_e_recusada(self):
        at = self.abrir()
        self.campo(at, "Matemática").set_value(550.25)
        at.button[0].click().run()
        self.assertIn("no máximo uma casa decimal", at.error[0].value)

    def test_notas_nao_vao_para_a_url(self):
        at = self.abrir()
        self.campo(at, "Ciências Humanas").set_value(700.0)
        at.button[0].click().run()
        self.assertEqual(dict(at.query_params), {})


if __name__ == "__main__":
    unittest.main()
