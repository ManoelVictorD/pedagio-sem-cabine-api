"""Mutacao dirigida: cada mutante precisa quebrar a bateria de expectativas."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BATERIA = """
import sys
sys.path.insert(0, sys.argv[1])
from pedagio_sem_cabine_api.core.prazo import consultar, entrada_de_dict
base = {"rodovia": "anchieta-imigrantes", "data_passagem": "2026-12-26",
        "tem_tag": False, "sentidos": 2, "data_referencia": "2026-12-31"}
r = consultar(entrada_de_dict(base))
assert r["vencimento"] == "2027-01-25", r
assert r["valor_referencia_centavos"] == 4060, r
assert r["multa_centavos"] == 19523, r
assert r["situacao"] == "dentro-do-prazo", r
tag = consultar(entrada_de_dict({**base, "tem_tag": True}))
assert tag["situacao"] == "cobrado-na-tag", tag
outra = consultar(entrada_de_dict({**base, "rodovia": "outra-free-flow"}))
assert outra["valor_referencia_centavos"] is None, outra
print("bateria OK")
"""


def rodar_bateria(src: Path) -> bool:
    processo = subprocess.run(
        [sys.executable, "-c", BATERIA, str(src)],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return processo.returncode == 0


def main() -> int:
    config = json.loads((RAIZ / "mutation.config.json").read_text(encoding="utf-8"))
    if not rodar_bateria(RAIZ / "src"):
        print("bateria falha no código original: mutação sem sentido")
        return 1
    mortos = 0
    for mutante in config["mutantes"]:
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp)
            shutil.copytree(RAIZ / "src", destino / "src")
            shutil.copytree(RAIZ / "data", destino / "data")
            arquivo = destino / mutante["arquivo"]
            texto = arquivo.read_text(encoding="utf-8")
            if mutante["de"] not in texto:
                print(f"mutante {mutante['nome']}: alvo não encontrado")
                return 1
            arquivo.write_text(texto.replace(mutante["de"], mutante["para"], 1), encoding="utf-8")
            if rodar_bateria(destino / "src"):
                print(f"mutante SOBREVIVEU: {mutante['nome']}")
            else:
                mortos += 1
                print(f"mutante morto: {mutante['nome']}")
    total = len(config["mutantes"])
    placar = round(100 * mortos / total)
    print(f"mutação: {mortos}/{total} mortos, placar {placar}, break {config['break']}")
    return 0 if placar >= config["break"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
