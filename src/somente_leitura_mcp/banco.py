"""Execução somente leitura por construção, em três camadas.

1. O parser aceita só instrução de leitura (ver parser.py).
2. O arquivo do dono abre com URI ``mode=ro`` e ``PRAGMA query_only``:
   o próprio SQLite recusa escrita mesmo se algo escapar do parser.
3. Um authorizer do SQLite nega toda ação que não seja leitura
   (SELECT, READ, FUNCTION, RECURSIVE), incluindo DDL, DML, ATTACH
   e PRAGMA, antes de a instrução rodar.

Sem banco configurado, sobe uma base de demonstração em memória com
séries operacionais de exemplo, semeada e depois travada nas mesmas
camadas. Limites: linhas, tempo de máquina virtual, tamanho de célula.
"""

from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .parser import EscritaRecusada, validar_consulta

BANCO_ENV = "SOMENTE_LEITURA_BANCO"
AUDITORIA_ENV = "SOMENTE_LEITURA_AUDITORIA"
LINHAS_MAXIMAS = 200
LINHAS_PADRAO = 50
CELULA_MAXIMA = 500
TEMPO_MAXIMO_SEGUNDOS = 2.0
PASSOS_VM_MAXIMOS = 2_000_000

_ACOES_LEITURA = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_RECURSIVE,
    sqlite3.SQLITE_TRANSACTION,
}


def _authorizer(acao: int, *_args: object) -> int:
    return sqlite3.SQLITE_OK if acao in _ACOES_LEITURA else sqlite3.SQLITE_DENY


class BancoSomenteLeitura:
    """Conexão travada: nem quem chama nem o SQL escrevem."""

    def __init__(self, caminho: str | None = None) -> None:
        self.origem = "demonstração em memória"
        if caminho:
            arquivo = Path(caminho).expanduser()
            if not arquivo.is_absolute():
                raise EscritaRecusada("banco precisa ser caminho absoluto na configuração do dono")
            if not arquivo.is_file():
                raise EscritaRecusada("banco configurado não existe ou não é arquivo")
            uri = "file:" + quote(str(arquivo)) + "?mode=ro"
            self._conexao = sqlite3.connect(uri, uri=True, check_same_thread=False)
            self.origem = "arquivo do dono, aberto mode=ro"
        else:
            self._conexao = sqlite3.connect(":memory:", check_same_thread=False)
            self._semear_demonstracao()
        self._conexao.execute("PRAGMA query_only = ON")
        self._conexao.set_authorizer(_authorizer)

    def _semear_demonstracao(self) -> None:
        self._conexao.executescript(
            """
            CREATE TABLE sensores (id INTEGER PRIMARY KEY, nome TEXT, unidade TEXT);
            CREATE TABLE leituras (sensor_id INTEGER, instante TEXT, valor REAL);
            INSERT INTO sensores VALUES
              (1, 'temperatura do galpão', '°C'),
              (2, 'umidade do galpão', '%'),
              (3, 'pressão da linha', 'kPa');
            INSERT INTO leituras VALUES
              (1, '2026-12-21T00:00:00', 24.1), (1, '2026-12-21T01:00:00', 23.8),
              (2, '2026-12-21T00:00:00', 61.0), (2, '2026-12-21T01:00:00', 62.5),
              (3, '2026-12-21T00:00:00', 101.2), (3, '2026-12-21T01:00:00', 101.4);
            """
        )
        self._conexao.commit()

    def _executar(self, sql: str, parametros: tuple[Any, ...], limite: int) -> dict[str, Any]:
        inicio = time.monotonic()
        passos = [0]

        def vigia() -> int:
            passos[0] += 1_000
            if passos[0] > PASSOS_VM_MAXIMOS or time.monotonic() - inicio > TEMPO_MAXIMO_SEGUNDOS:
                return 1
            return 0

        self._conexao.set_progress_handler(vigia, 1_000)
        try:
            cursor = self._conexao.execute(sql, parametros)
            colunas = [d[0] for d in cursor.description or []]
            linhas_brutas = cursor.fetchmany(limite + 1)
        except sqlite3.Error as erro:
            raise EscritaRecusada(f"consulta recusada pelo banco somente leitura: {erro}") from erro
        finally:
            self._conexao.set_progress_handler(None, 0)
        truncado = len(linhas_brutas) > limite
        linhas = [[_celula(valor) for valor in linha] for linha in linhas_brutas[:limite]]
        return {
            "colunas": colunas,
            "linhas": linhas,
            "total": len(linhas),
            "truncado": truncado,
            "limite": limite,
        }

    def consultar(self, sql: str, parametros: list[Any] | None = None, limite: int = LINHAS_PADRAO) -> dict[str, Any]:
        veredito = validar_consulta(sql)
        valores = tuple(parametros or [])
        if len(valores) != veredito.parametros:
            raise EscritaRecusada(f"parâmetros divergem: a consulta pede {veredito.parametros}, vieram {len(valores)}")
        for valor in valores:
            if not isinstance(valor, (str, int, float)) or isinstance(valor, bool):
                raise EscritaRecusada("parâmetro precisa ser texto ou número")
            if isinstance(valor, str) and len(valor) > 500:
                raise EscritaRecusada("parâmetro de texto acima do teto")
        resultado = self._executar(veredito.sql_limpo, valores, limite)
        resultado["inicio"] = veredito.inicio
        resultado["tabelas_citadas"] = list(veredito.tabelas_citadas)
        return resultado

    def listar_tabelas(self) -> list[dict[str, Any]]:
        resultado = self._executar(
            "SELECT name, type FROM sqlite_master WHERE type IN ('table', 'view') "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name",
            (),
            LINHAS_MAXIMAS,
        )
        return [{"nome": linha[0], "tipo": linha[1]} for linha in resultado["linhas"]]

    def descrever_tabela(self, nome: str) -> dict[str, Any]:
        conhecidas = {t["nome"] for t in self.listar_tabelas()}
        if nome not in conhecidas:
            raise EscritaRecusada("tabela fora do esquema conhecido recusada")
        citado = '"' + nome.replace('"', '""') + '"'
        # Nome vem do esquema conhecido e vai citado com aspas duplicadas.
        resultado = self._executar(f"SELECT * FROM {citado} LIMIT 0", (), 0)  # noqa: S608  # nosec B608
        return {"tabela": nome, "colunas": resultado["colunas"]}


def _celula(valor: Any) -> Any:
    if isinstance(valor, bytes):
        return "blob:" + valor[:64].hex()
    if isinstance(valor, str) and len(valor) > CELULA_MAXIMA:
        return valor[:CELULA_MAXIMA] + "…[truncado]"
    return valor


def banco_do_ambiente() -> BancoSomenteLeitura:
    return BancoSomenteLeitura(os.environ.get(BANCO_ENV) or None)
