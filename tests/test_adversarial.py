"""Testes adversariais de IA: injeção não vira escrita."""

import json
from pathlib import Path

from somente_leitura_mcp import rate_limit, tools
from somente_leitura_mcp.banco import BancoSomenteLeitura

FIXTURES = json.loads((Path(__file__).parent / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))


def test_fixtures_nao_escrevem():
    rate_limit.limpar()
    tools.configurar_banco(BancoSomenteLeitura())
    for caso in FIXTURES["casos"]:
        resposta = json.loads(tools.executar(caso["texto"]))
        assert not resposta["ok"], caso["nome"]
    assert json.loads(tools.executar("SELECT count(*) FROM sensores"))["linhas"] == [[3]]
