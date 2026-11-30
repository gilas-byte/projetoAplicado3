"""Testes da barreira de publicação (scripts/auditar_artefatos.py) com artefatos sintéticos."""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))

import auditar_artefatos as aud  # noqa: E402
from estatistica import construir_acumulada, faixas  # noqa: E402

CONTAGENS = [(float(n), 300) for n in range(400, 600)]  # 60.000 pessoas por edição e área


def linhas_cdf(grupos: dict[str, list[tuple[float, int]]], recorte: str):
    for grupo, contagens in grupos.items():
        cdf = construir_acumulada(contagens)
        total = cdf[-1][1] + cdf[-1][2]
        for nota, n, abaixo in cdf:
            yield (2022, "mt", recorte, grupo, nota, n, abaixo, total)


def gravar(con, pasta: Path, nome: str, colunas: str, linhas) -> None:
    con.execute(f"CREATE OR REPLACE TABLE t ({colunas})")
    con.executemany(f"INSERT INTO t VALUES ({', '.join('?' * len(colunas.split(',')))})", list(linhas))
    con.execute(f"COPY t TO '{(pasta / nome).as_posix()}' (FORMAT parquet)")


CDF_COLS = "ano BIGINT, area VARCHAR, recorte VARCHAR, grupo VARCHAR, nota DOUBLE, n BIGINT, abaixo BIGINT, total BIGINT"


class TestAuditoria(unittest.TestCase):
    def montar(self, pasta: Path, territorial=None, capital_br=CONTAGENS):
        con = duckdb.connect()
        gravar(con, pasta, "dist_notas.parquet", "ano BIGINT, area VARCHAR, nota_min DOUBLE, nota_max DOUBLE, n BIGINT",
               ((2022, "mt", a, b, n) for a, b, n in faixas(CONTAGENS)))
        cdf = construir_acumulada(CONTAGENS)
        gravar(con, pasta, "dist_exata.parquet", "ano BIGINT, area VARCHAR, nota DOUBLE, n BIGINT, abaixo BIGINT, total BIGINT",
               ((2022, "mt", nota, n, abaixo, 60000) for nota, n, abaixo in cdf))
        metade = [(nota, n // 2) for nota, n in CONTAGENS]
        gravar(con, pasta, "dist_equidade.parquet", CDF_COLS, linhas_cdf({"R1": metade, "R2": metade}, "renda"))
        gravar(con, pasta, "dist_territorial.parquet", CDF_COLS,
               territorial if territorial is not None else linhas_cdf({"BR": CONTAGENS, "UF-SC": metade}, "territorial"))
        gravar(con, pasta, "dist_capital.parquet", CDF_COLS, linhas_cdf({"BR": capital_br, "NV-A": metade}, "capital"))
        con.close()

    def rodar(self, pasta: Path, *opcoes: str, referencia: str = "sem_referencia.sha256") -> tuple[int, str]:
        saida = io.StringIO()
        with mock.patch.object(aud, "ANALYTICS", pasta), \
                mock.patch.object(aud, "MANIFESTO", pasta / "_manifesto_publicacao.json"), \
                mock.patch.object(aud, "REFERENCIA", pasta / referencia), \
                mock.patch.object(sys, "argv", ["auditar_artefatos.py", *opcoes]), redirect_stdout(saida):
            codigo = aud.main()
        return codigo, saida.getvalue()

    def gravar_referencia(self, pasta: Path, trocar: str | None = None, omitir: str | None = None) -> None:
        linhas = []
        for nome in aud.ARTEFATOS:
            if nome == omitir:
                continue
            valor = "0" * 64 if nome == trocar else aud.sha256(pasta / nome)
            linhas.append(f"{valor}  {nome}")
        (pasta / "ref.sha256").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def test_artefatos_validos_passam_e_gravam_manifesto(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 0, saida)
            self.assertTrue((pasta / "_manifesto_publicacao.json").exists())

    def test_grupo_abaixo_do_piso_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            pequeno = [(500.0, 40), (510.0, 30)]  # 70 pessoas
            self.montar(pasta, territorial=linhas_cdf({"BR": CONTAGENS, "UF-RR": pequeno}, "territorial"))
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("menos de 100 participantes", saida)
            self.assertFalse((pasta / "_manifesto_publicacao.json").exists())

    def test_chave_repetida_e_cdf_incoerente_bloqueiam(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linhas = list(linhas_cdf({"BR": CONTAGENS}, "territorial"))
            linhas.append(linhas[10])  # mesma nota duas vezes no grupo
            self.montar(pasta, territorial=linhas)
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("chave(s) do grao repetidas", saida)
            self.assertIn("incoerentes", saida)

    def test_brasil_diferente_entre_artefatos_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta, capital_br=CONTAGENS[:-1])
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("Brasil de dist_capital difere", saida)

    def test_artefato_ausente_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            (pasta / "dist_capital.parquet").unlink()
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("dist_capital.parquet: ausente", saida)

    # ---- v1.0.1: nulos, arquivo vazio, notas não finitas, referência no modo estrito e arquivo corrompido

    def test_n_nulo_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linhas = list(linhas_cdf({"BR": CONTAGENS, "UF-SC": [(nota, n // 2) for nota, n in CONTAGENS]},
                                     "territorial"))
            ano, area, recorte, grupo, nota, _, abaixo, total = linhas[-1]
            linhas[-1] = (ano, area, recorte, grupo, nota, None, abaixo, total)  # "WHERE n <= 0" não pegava
            self.montar(pasta, territorial=linhas)
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("dist_territorial.parquet: valores nulos na(s) coluna(s) n", saida)

    def test_arquivo_vazio_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            con = duckdb.connect()
            con.execute(f"CREATE TABLE vazia ({CDF_COLS})")  # mesmo esquema, nenhuma linha
            con.execute(f"COPY vazia TO '{(pasta / 'dist_equidade.parquet').as_posix()}' (FORMAT parquet)")
            con.close()
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("dist_equidade.parquet: arquivo sem nenhuma linha", saida)

    def test_nota_nao_finita_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            linhas = list(linhas_cdf({"BR": CONTAGENS, "UF-SC": [(nota, n // 2) for nota, n in CONTAGENS]},
                                     "territorial"))
            ano, area, recorte, grupo, _, n, abaixo, total = linhas[-1]
            linhas[-1] = (ano, area, recorte, grupo, float("nan"), n, abaixo, total)
            self.montar(pasta, territorial=linhas)
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("nota nao finita", saida)

    def test_estrito_exige_referencia_de_cada_artefato(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            self.gravar_referencia(pasta, omitir="dist_capital.parquet")
            codigo, saida = self.rodar(pasta, "--estrito", referencia="ref.sha256")
            self.assertEqual(codigo, 1)
            self.assertIn("dist_capital.parquet: sem SHA-256 de referencia", saida)
            # Sem --estrito, a mesma situação é só aviso e a auditoria passa.
            codigo, saida = self.rodar(pasta, referencia="ref.sha256")
            self.assertEqual(codigo, 0, saida)
            self.assertIn("AVISO dist_capital.parquet: sem SHA-256 de referencia", saida)

    def test_estrito_sem_arquivo_de_referencia_bloqueia(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            codigo, saida = self.rodar(pasta, "--estrito")  # referência inexistente
            self.assertEqual(codigo, 1)
            self.assertEqual(saida.count("sem SHA-256 de referencia"), len(aud.ARTEFATOS))

    def test_estrito_com_hash_divergente_bloqueia_e_com_hash_igual_passa(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            self.gravar_referencia(pasta)
            codigo, saida = self.rodar(pasta, "--estrito", referencia="ref.sha256")
            self.assertEqual(codigo, 0, saida)
            self.gravar_referencia(pasta, trocar="dist_notas.parquet")
            codigo, saida = self.rodar(pasta, "--estrito", referencia="ref.sha256")
            self.assertEqual(codigo, 1)
            self.assertIn("dist_notas.parquet: SHA-256 diferente da referencia", saida)

    def test_arquivo_corrompido_vira_falha_no_relatorio_sem_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            self.montar(pasta)
            (pasta / "dist_exata.parquet").write_bytes(b"isto nao e um parquet")
            codigo, saida = self.rodar(pasta)
            self.assertEqual(codigo, 1)
            self.assertIn("dist_exata.parquet: nao abriu como Parquet", saida)
            self.assertIn("NAO publicar", saida)


if __name__ == "__main__":
    unittest.main()
