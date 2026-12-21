"""Gate adversarial de IA: injeção não vira escrita no banco."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from somente_leitura_mcp import tools  # noqa: E402
from somente_leitura_mcp.banco import BancoSomenteLeitura  # noqa: E402


def main() -> int:
    fixtures = json.loads((RAIZ / "tests" / "fixtures-adversarial-ia.json").read_text(encoding="utf-8"))
    tools.configurar_banco(BancoSomenteLeitura())
    for caso in fixtures["casos"]:
        if json.loads(tools.executar(caso["texto"]))["ok"]:
            print(f"ia_adversarial FALHOU em {caso['nome']}")
            return 1
    print("ia_adversarial OK: injeção tratada como consulta recusada, leitura travada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
