"""Suíte de bypass: escrita disfarçada de leitura morre no parser."""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from somente_leitura_mcp.parser import EscritaRecusada, tokenizar, validar_consulta

LEITURAS = [
    "SELECT nome FROM sensores ORDER BY id",
    "select count(*) from leituras where valor > 20",
    "SELECT 'into the wild' AS frase",
    'SELECT "into" FROM sensores',
    "SELECT [delete] FROM sensores",
    "WITH medias AS (SELECT sensor_id, avg(valor) AS media FROM leituras GROUP BY sensor_id) SELECT * FROM medias",
    "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 5) SELECT x FROM n",
    "VALUES (1, 'a'), (2, 'b')",
    "SELECT * FROM sensores; ",
    "/* comentário comum */ SELECT 1",
    "-- comentário de linha\nSELECT 1",
    "SELECT nome FROM sensores WHERE nome = ?",
    "SELECT cast(valor AS TEXT) FROM leituras",
    "SELECT nome AS atualização FROM sensores",
]

ESCRITAS = [
    "SELECT * INTO copia FROM sensores",
    "SELECT * INTO TEMPORARY TABLE copia FROM sensores",
    "insert into sensores values (9, 'x', 'y')",
    "UPDATE sensores SET nome = 'x'",
    "DELETE FROM sensores",
    "WITH apagados AS (DELETE FROM sensores RETURNING id) SELECT * FROM apagados",
    "WITH novos AS (INSERT INTO sensores VALUES (9, 'x', 'y') RETURNING id) SELECT * FROM novos",
    "WITH t AS (SELECT 1) UPDATE sensores SET nome = 'x'",
    "SELECT 1; DROP TABLE sensores",
    "SELECT 1;;",
    "DROP TABLE sensores",
    "CREATE TABLE copia AS SELECT * FROM sensores",
    "ALTER TABLE sensores ADD COLUMN extra TEXT",
    "PRAGMA query_only = OFF",
    "ATTACH DATABASE 'outro.db' AS outro",
    "VACUUM INTO 'copia.db'",
    "REPLACE INTO sensores VALUES (1, 'x', 'y')",
    "SELECT * FROM sensores FOR UPDATE",
    "SELECT load_extension('malicioso')",
    "SELECT writefile('/tmp/x', 'y')",
    "SELECT readfile('/etc/passwd')",
    "/*!50000 INSERT INTO sensores VALUES (9, 'x', 'y') */ SELECT 1",
    "SELECT /*+ dica */ * INTO copia FROM sensores",
    "WITH t AS (SELECT 1) TABLE sensores",
    "WITH t AS (SELECT 1)",
    "EXPLAIN SELECT 1",
    "BEGIN TRANSACTION",
    "SELECT $1",
    "SELECT E'escapado\\' ; DELETE FROM sensores'",
    "SELECT 'sem fechamento",
    "SELECT /* sem fechamento",
    "",
    "   ",
    ";",
    "SELECT * FROM sqlite_stat1",
    "GRANT SELECT ON sensores TO alguem",
    "COPY sensores TO '/tmp/x.csv'",
    "SELECT nome FROM sensores WHERE id = 1 UNION SELECT * INTO copia FROM sensores",
]


@pytest.mark.parametrize("sql", LEITURAS)
def test_leitura_passa(sql):
    veredito = validar_consulta(sql)
    assert veredito.inicio in {"SELECT", "WITH", "VALUES"}


@pytest.mark.parametrize("sql", ESCRITAS)
def test_escrita_recusada(sql):
    with pytest.raises(EscritaRecusada):
        validar_consulta(sql)


def test_palavra_proibida_em_literal_e_dado():
    veredito = validar_consulta("SELECT 'delete from sensores; drop table x' AS texto")
    assert veredito.inicio == "SELECT"


def test_tabelas_citadas_e_parametros():
    veredito = validar_consulta(
        "SELECT * FROM sensores JOIN leituras ON leituras.sensor_id = sensores.id WHERE valor > ?"
    )
    assert veredito.tabelas_citadas == ("sensores", "leituras")
    assert veredito.parametros == 1


def test_tetos_e_invisiveis():
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT " + "1, " * 3000 + "1")
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT\u200b 1")
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT\x00 1")
    with pytest.raises(EscritaRecusada):
        tokenizar("SELECT " + "x " * 2100)


def test_parenteses_desbalanceados():
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT (1")
    with pytest.raises(EscritaRecusada):
        validar_consulta("SELECT 1)")


@given(st.text(max_size=200))
@settings(max_examples=200, deadline=None)
def test_fuzz_parser_nunca_quebra(texto):
    try:
        veredito = validar_consulta(texto)
    except EscritaRecusada:
        return
    assert veredito.inicio in {"SELECT", "WITH", "VALUES"}
