"""E2E MCP real por stdio: listar ferramentas e chamar cada uma."""

import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

RAIZ = Path(__file__).resolve().parents[1]


async def test_e2e_stdio_ferramentas():
    ambiente = dict(os.environ)
    ambiente["PYTHONPATH"] = str(RAIZ / "src")
    parametros = StdioServerParameters(
        command=sys.executable,
        args=["-m", "somente_leitura_mcp"],
        env=ambiente,
    )
    async with stdio_client(parametros) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            nomes = {f.name for f in (await sessao.list_tools()).tools}
            assert nomes == {
                "validar_consulta",
                "executar_consulta",
                "listar_tabelas",
                "descrever_tabela",
                "consultar_valor_publico",
                "explicar_caso",
                "saude_somente_leitura",
                "consultar_auditoria",
            }
            resultado = await sessao.call_tool("executar_consulta", {"sql": "SELECT nome FROM sensores WHERE id = 1"})
            assert "temperatura" in json.loads(resultado.content[0].text)["linhas"][0][0]
            resultado = await sessao.call_tool("executar_consulta", {"sql": "SELECT * INTO copia FROM sensores"})
            assert json.loads(resultado.content[0].text)["ok"] is False
            resultado = await sessao.call_tool("explicar_caso", {})
            assert json.loads(resultado.content[0].text)["cve"]["id"] == "CVE-2026-154815"
