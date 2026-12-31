"""Passada ESP-08 a ESP-14 de 31/12/2026 (baseline A200).

ESP-14 (MC/DC, NPR 7150.2D): decisão crítica ``validar_consulta``:
aceita = instrução única E começo de leitura E sem palavra de
escrita E leitura principal presente. Caso base aceito e um par por
condição recusando sozinha: 4 de 4 condições provadas.

ESP-10 (SRE caixa-preta e caixa-branca): sintoma de fora é o
veredito da ferramenta de validação; causa por dentro é o registro
de auditoria do mesmo veredito, sem consulta em claro.

ESP-12 (SSDF PW.5.1): padrão versionado e família S do Ruff presentes.
"""

import json
from pathlib import Path

import pytest

from somente_leitura_mcp.parser import EscritaRecusada, validar_consulta
from somente_leitura_mcp.tools import consultar_auditoria, validar

RAIZ = Path(__file__).resolve().parents[1]


def test_mcdc_caso_base_aceito() -> None:
    veredito = validar_consulta("SELECT nome FROM clientes WHERE id = ?")
    assert veredito.inicio == "SELECT"
    assert veredito.tabelas_citadas == ("clientes",)


def test_mcdc_so_segunda_instrucao_recusa() -> None:
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT nome FROM clientes; SELECT nome FROM pedidos")


def test_mcdc_so_comeco_de_escrita_recusa() -> None:
    with pytest.raises(EscritaRecusada):
        validar_consulta("UPDATE clientes SET nome = 'x'")


def test_mcdc_so_palavra_de_escrita_no_meio_recusa() -> None:
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT nome FROM clientes WHERE nome = 'x' DROP")


def test_mcdc_so_with_sem_leitura_principal_recusa() -> None:
    with pytest.raises(EscritaRecusada):
        validar_consulta("WITH t AS (SELECT 1 AS n) TABLE t")


def test_caixa_preta_veredito_e_caixa_branca_auditoria() -> None:
    resposta = json.loads(validar("SELECT nome FROM clientes"))
    assert resposta["permitido"] is True
    trilha = consultar_auditoria(5)
    assert "validar_consulta" in trilha
    assert "SELECT nome FROM clientes" not in trilha


def test_padrao_codificacao_segura_cobrado() -> None:
    padrao = (RAIZ / "docs" / "CODIFICACAO-SEGURA.md").read_text(encoding="utf-8")
    assert "PW.5.1" in padrao
    assert "parser.py" in padrao
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert '"S"' in pyproject
