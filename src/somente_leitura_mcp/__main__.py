"""Entrada de linha de comando: stdio, banco só do dono."""

from __future__ import annotations

import argparse
import sys

from .banco import BANCO_ENV
from .server import run


def main(argv: list[str] | None = None) -> int:
    analisador = argparse.ArgumentParser(
        prog="somente-leitura-mcp",
        description="Servidor MCP de consulta somente leitura por construção (stdio).",
    )
    analisador.add_argument(
        "--banco",
        default=None,
        metavar="ARQUIVO",
        help=f"banco SQLite do dono, aberto mode=ro; sem ele vale {BANCO_ENV}; sem nenhum, demonstração em memória",
    )
    argumentos = analisador.parse_args(argv)
    try:
        run(argumentos.banco)
    except (ValueError, OSError) as erro:
        print(f"erro de configuração: {erro}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
