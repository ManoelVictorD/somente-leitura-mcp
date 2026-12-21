"""Ferramentas: leitura executada, escrita recusada, auditoria limpa."""

import json
import sqlite3

import pytest

from somente_leitura_mcp import auditoria, rate_limit, tools
from somente_leitura_mcp.banco import BancoSomenteLeitura


@pytest.fixture(autouse=True)
def limpar():
    rate_limit.limpar()
    auditoria.limpar()
    tools.configurar_banco(BancoSomenteLeitura())
    yield


def test_executar_leitura_com_teto():
    resposta = json.loads(tools.executar("SELECT nome FROM sensores ORDER BY id", limite=2))
    assert resposta["ok"] and resposta["total"] == 2 and resposta["truncado"] is True
    assert resposta["colunas"] == ["nome"]


def test_executar_com_parametro_ligado():
    resposta = json.loads(tools.executar("SELECT nome FROM sensores WHERE id = ?", [2]))
    assert resposta["ok"] and resposta["linhas"] == [["umidade do galpão"]]
    assert not json.loads(tools.executar("SELECT nome FROM sensores WHERE id = ?", []))["ok"]
    assert not json.loads(tools.executar("SELECT nome FROM sensores WHERE id = ?", [True]))["ok"]


def test_escrita_pelas_ferramentas():
    for sql in [
        "SELECT * INTO copia FROM sensores",
        "DELETE FROM sensores",
        "WITH x AS (UPDATE sensores SET nome = 'y' RETURNING id) SELECT * FROM x",
    ]:
        assert not json.loads(tools.executar(sql))["ok"], sql
        assert json.loads(tools.validar(sql))["permitido"] is False
    assert json.loads(tools.validar("SELECT 1"))["permitido"] is True
    # Nada foi escrito: as três linhas continuam lá.
    assert json.loads(tools.executar("SELECT count(*) FROM sensores"))["linhas"] == [[3]]


def test_esquema_listar_e_descrever():
    tabelas = json.loads(tools.listar_tabelas())
    assert [t["nome"] for t in tabelas["tabelas"]] == ["leituras", "sensores"]
    descricao = json.loads(tools.descrever_tabela("sensores"))
    assert descricao["colunas"] == ["id", "nome", "unidade"]
    assert not json.loads(tools.descrever_tabela("sensores; DROP TABLE sensores"))["ok"]


def test_auditoria_sem_sql_nem_resultado():
    tools.executar("SELECT nome FROM sensores")
    tools.executar("DELETE FROM sensores")
    registros = json.loads(tools.consultar_auditoria())["registros"]
    bruto = json.dumps(registros)
    assert "sensores" not in bruto and "temperatura" not in bruto
    assert registros[0]["permitido"] is True and registros[1]["permitido"] is False


def test_valores_publicos_e_caso():
    caso = json.loads(tools.explicar_caso())
    assert caso["cve"]["id"] == "CVE-2026-154815"
    assert caso["cve"]["severidade"] is None
    assert caso["cve"]["versoes_afetadas"] == "0.3.0 até antes de 0.4.0"
    assert caso["base_versao"] == "2026.12.21"
    assert json.loads(tools.consultar_valor_publico("checklist_leitura"))["ok"]
    assert not json.loads(tools.consultar_valor_publico("../../etc/passwd"))["ok"]


def test_banco_do_dono_mode_ro(tmp_path):
    arquivo = tmp_path / "operacional.db"
    conexao = sqlite3.connect(arquivo)
    conexao.execute("CREATE TABLE medidas (valor REAL)")
    conexao.execute("INSERT INTO medidas VALUES (1.5)")
    conexao.commit()
    conexao.close()
    banco = BancoSomenteLeitura(str(arquivo))
    assert banco.consultar("SELECT valor FROM medidas")["linhas"] == [[1.5]]
    with pytest.raises(ValueError):
        BancoSomenteLeitura("relativo.db")
    with pytest.raises(ValueError):
        BancoSomenteLeitura(str(tmp_path / "ausente.db"))
