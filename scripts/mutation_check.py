"""Mutação dirigida do parser: cada mutante precisa morrer nos testes.

Troca uma decisão crítica da gramática de leitura por vez, roda a
suíte de bypass e exige falha. Mutante vivo reprova o gate. O
arquivo original é sempre restaurado, mesmo com erro.
"""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ALVO = RAIZ / "src" / "somente_leitura_mcp" / "parser.py"
MUTANTES = [
    ("palavra proibida aceita", "            if palavra in PROIBIDAS:", "            if False:"),
    (
        "início qualquer aceito",
        '    if primeira.tipo != "palavra" or primeira.valor.upper() not in INICIOS_LEITURA:',
        "    if False:",
    ),
    (
        "segunda instrução aceita",
        '    if any(t.tipo == "simbolo" and t.valor == ";" for t in corpo):',
        "    if False:",
    ),
    (
        "comentário executável aceito",
        '            if sql.startswith("/*!", i) or sql.startswith("/*+", i):',
        "            if False:",
    ),
    (
        "WITH sem leitura aceito",
        "    if not leitura_principal:",
        "    if False:",
    ),
]


def main() -> int:
    original = ALVO.read_text(encoding="utf-8")
    mortos = 0
    try:
        for nome, trecho, troca in MUTANTES:
            if trecho not in original:
                print(f"mutação FALHOU: trecho do mutante '{nome}' não encontrado")
                return 1
            ALVO.write_text(original.replace(trecho, troca, 1), encoding="utf-8")
            resultado = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_parser.py"],
                cwd=RAIZ,
                capture_output=True,
                text=True,
                timeout=600,
                check=False,
            )
            if resultado.returncode == 0:
                print(f"mutante VIVO: {nome}")
            else:
                mortos += 1
                print(f"mutante morto: {nome}")
            ALVO.write_text(original, encoding="utf-8")
    finally:
        ALVO.write_text(original, encoding="utf-8")
    print(f"mutação dirigida: {mortos}/{len(MUTANTES)} mutantes mortos")
    return 0 if mortos == len(MUTANTES) else 1


if __name__ == "__main__":
    sys.exit(main())
