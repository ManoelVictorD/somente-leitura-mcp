"""CLI: banco inválido retorna erro sem subir servidor."""

from somente_leitura_mcp.__main__ import main


def test_banco_relativo_retorna_erro(capsys):
    assert main(["--banco", "relativo.db"]) == 2
    assert "absoluto" in capsys.readouterr().err


def test_banco_ausente_retorna_erro(capsys, tmp_path):
    assert main(["--banco", str(tmp_path / "ausente.db")]) == 2
    assert "não existe" in capsys.readouterr().err
