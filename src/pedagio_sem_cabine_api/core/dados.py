"""Carregamento e validação dos dados da regra e do frescor.

Dado sem fonte, sem data de conferência ou com valor divergente do
núcleo reprova na carga: a API não sobe com dado que não da para auditar.
"""

from __future__ import annotations

import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .prazo import FREE_FLOW_DESDE, MULTA_CENTAVOS, PRAZO_DIAS, VALOR_ANCHIETA_IMIGRANTES_CENTAVOS


def diretorio_dados() -> Path:
    configurado = os.environ.get("PEDAGIO_DADOS")
    if configurado:
        return Path(configurado)
    return Path(__file__).resolve().parents[3] / "data"


def _ler_json(nome: str) -> dict[str, Any]:
    caminho = diretorio_dados() / nome
    with caminho.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict):
        raise ValueError(f"{nome}: objeto JSON obrigatório")
    return dados


def carregar_regra() -> dict[str, Any]:
    dados = _ler_json("regra-pedagio.json")
    regra = dados.get("regra")
    if not isinstance(regra, dict):
        raise ValueError("regra-pedagio.json: bloco regra obrigatório")
    if regra.get("prazo_dias") != PRAZO_DIAS:
        raise ValueError("regra-pedagio.json: prazo diverge do núcleo")
    if regra.get("multa_centavos") != MULTA_CENTAVOS:
        raise ValueError("regra-pedagio.json: multa diverge do núcleo")
    if regra.get("valor_anchieta_imigrantes_centavos") != VALOR_ANCHIETA_IMIGRANTES_CENTAVOS:
        raise ValueError("regra-pedagio.json: valor diverge do núcleo")
    if regra.get("free_flow_desde") != FREE_FLOW_DESDE.isoformat():
        raise ValueError("regra-pedagio.json: início do free flow diverge do núcleo")
    fontes = dados.get("fontes")
    if not isinstance(fontes, list) or not fontes:
        raise ValueError("regra-pedagio.json: fontes obrigatorias")
    for fonte in fontes:
        for campo in ("id", "nome", "assunto", "fonte", "data_fonte", "data_conferencia"):
            if not fonte.get(campo):
                raise ValueError(f"regra-pedagio.json: fonte sem {campo}")
        date.fromisoformat(str(fonte["data_fonte"]))
        date.fromisoformat(str(fonte["data_conferencia"]))
    return dados


def carregar_frescor() -> dict[str, Any]:
    dados = _ler_json("frescor.json")
    atualizado = date.fromisoformat(str(dados["atualizado_em"]))
    validade = int(dados["validade_dias"])
    if validade <= 0:
        raise ValueError("frescor.json: validade_dias positiva obrigatória")
    dados["valido_ate"] = (atualizado + timedelta(days=validade)).isoformat()
    return dados


def frescor_vencido(hoje: date | None = None) -> bool:
    frescor = carregar_frescor()
    return (hoje or date.today()) > date.fromisoformat(str(frescor["valido_ate"]))
