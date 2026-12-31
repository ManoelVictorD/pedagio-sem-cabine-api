"""Falha alto quando o frescor dos dados vence: regra velha não passa calada."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pedagio_sem_cabine_api.core.dados import carregar_frescor, frescor_vencido  # noqa: E402

if __name__ == "__main__":
    frescor = carregar_frescor()
    print(f"frescor: atualizado em {frescor['atualizado_em']}, válido até {frescor['valido_ate']}")
    if frescor_vencido():
        print("FRESCOR VENCIDO: reconferir valor, prazo e multa do free flow")
        raise SystemExit(1)
    print("frescor OK")
