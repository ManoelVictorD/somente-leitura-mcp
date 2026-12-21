"""Alvo de fuzz do parser: SQL arbitrário nunca quebra nem escreve.

Uso: python fuzz/fuzz_validate.py (atheris, workflow agendado).
Sem atheris, roda uma passada determinística de fumaça.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from somente_leitura_mcp.parser import EscritaRecusada, validar_consulta  # noqa: E402


def exercitar(dados: bytes) -> None:
    texto = dados.decode("utf-8", errors="ignore")[:500]
    try:
        veredito = validar_consulta(texto)
    except EscritaRecusada:
        return
    assert veredito.inicio in {"SELECT", "WITH", "VALUES"}


def main() -> int:
    try:
        import atheris
    except ImportError:
        for amostra in [
            b"",
            b"SELECT 1",
            b"SELECT * INTO t FROM x",
            b"\x00\xff" * 50,
            b"WITH a AS (DELETE FROM t) SELECT 1",
        ]:
            exercitar(amostra)
        print("fuzz fumaça OK (atheris ausente neste ambiente)")
        return 0
    atheris.Setup(sys.argv, exercitar)
    atheris.Fuzz()
    return 0


if __name__ == "__main__":
    sys.exit(main())
