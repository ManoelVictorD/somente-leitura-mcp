"""Cobertura das bordas: servidor, auditoria em arquivo, limites."""

import json
import os
import stat

import pytest

from somente_leitura_mcp import auditoria, rate_limit, server, tools
from somente_leitura_mcp.banco import BancoSomenteLeitura
from somente_leitura_mcp.sanitize import validar_texto


@pytest.fixture(autouse=True)
def limpar():
    rate_limit.limpar()
    auditoria.limpar()
    tools.configurar_banco(BancoSomenteLeitura())
    yield


def test_ferramentas_do_servidor():
    assert json.loads(server.validar_consulta("SELECT 1"))["permitido"] is True
    assert json.loads(server.executar_consulta("SELECT count(*) FROM sensores"))["ok"]
    assert json.loads(server.listar_tabelas())["ok"]
    assert json.loads(server.descrever_tabela("leituras"))["ok"]
    assert json.loads(server.consultar_valor_publico("recusas"))["ok"]
    assert json.loads(server.explicar_caso())["ok"]
    assert json.loads(server.saude_somente_leitura())["ok"]
    assert json.loads(server.consultar_auditoria(5))["ok"]


def test_configurar_demonstracao_e_ambiente(monkeypatch):
    assert server.configurar().origem.startswith("demonstração")
    monkeypatch.delenv("SOMENTE_LEITURA_BANCO", raising=False)
    assert tools.configurar_banco().origem.startswith("demonstração")


def test_auditoria_em_arquivo_0600(tmp_path, monkeypatch):
    destino = tmp_path / "auditoria.log"
    monkeypatch.setenv("SOMENTE_LEITURA_AUDITORIA", str(destino))
    auditoria.registrar(permitido=True, ferramenta="executar_consulta", motivo="ok", caminho="SELECT 1", bytes_lidos=1)
    assert stat.S_IMODE(os.stat(destino).st_mode) == 0o600
    assert "SELECT" not in destino.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        auditoria.ultimos(0)


def test_limite_de_chamadas_e_texto():
    for _ in range(120):
        assert rate_limit.permitir("x", agora=1000.0)
    assert not rate_limit.permitir("x", agora=1000.0)
    assert rate_limit.permitir("x", agora=1061.0)
    with pytest.raises(ValueError):
        validar_texto("a" * 501)
    with pytest.raises(ValueError):
        validar_texto("invisível\u200b")
    with pytest.raises(ValueError):
        validar_texto(123)  # type: ignore[arg-type]


def test_bordas_das_ferramentas():
    assert not json.loads(tools.executar("SELECT * FROM tabela_que_nao_existe"))["ok"]
    assert not json.loads(tools.executar("SELECT 1", limite=0))["ok"]
    assert not json.loads(tools.consultar_auditoria(0))["ok"]
    saude = json.loads(tools.saude())
    assert saude["modo"] == "somente leitura por construção"
    assert len(saude["camadas"]) == 3


def test_celula_longa_e_blob_truncados():
    banco = BancoSomenteLeitura()
    resultado = banco.consultar("SELECT printf('%.*c', 900, 'x') AS longo")
    assert resultado["linhas"][0][0].endswith("[truncado]")
    resultado = banco.consultar("SELECT zeroblob(2) AS binario")
    assert resultado["linhas"][0][0] == "blob:0000"
