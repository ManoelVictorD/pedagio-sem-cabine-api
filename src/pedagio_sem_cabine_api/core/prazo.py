"""Núcleo puro do prazo do pedágio sem cabine.

No Sistema Anchieta-Imigrantes a cobrança eletrônica free flow começou
em 01/12/2026 a R$ 20,30 por sentido; quem não tem tag tem 30 dias para
pagar e depois recebe multa de R$ 195,23 e cinco pontos (cobertura de
20/12/2026 com dados das concessionárias; análise de mercado de
24/12/2026). Sem placa, sem consulta a base de terceiro: rodovia, data
da passagem e tem tag ou não entram, vencimento e situação saem.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

VERSAO_DADOS = "2026.12.31"
PRAZO_DIAS = 30
MULTA_CENTAVOS = 19523
MULTA_PONTOS = 5
VALOR_ANCHIETA_IMIGRANTES_CENTAVOS = 2030
FREE_FLOW_DESDE = date(2026, 12, 1)

RODOVIAS = ("anchieta-imigrantes", "outra-free-flow", "cabine-tradicional")
ROTULO_RODOVIA = {
    "anchieta-imigrantes": "Sistema Anchieta-Imigrantes (free flow desde 01/12/2026)",
    "outra-free-flow": "Outra rodovia free flow",
    "cabine-tradicional": "Rodovia com cabine tradicional",
}
FONTE = (
    "Cobertura de 20/12/2026 com dados das concessionárias do Sistema "
    "Anchieta-Imigrantes, registrada na análise de mercado de 24/12/2026"
)


class ErroDeEntrada(ValueError):
    """Entrada inválida com mensagem segura para devolver ao cliente."""


@dataclass(frozen=True)
class Entrada:
    rodovia: str
    data_passagem: date
    tem_tag: bool
    sentidos: int = 1
    data_referencia: date | None = None


def _data(valor: Any, campo: str) -> date:
    if isinstance(valor, date):
        return valor
    if not isinstance(valor, str):
        raise ErroDeEntrada(f"{campo}: data ISO obrigatória")
    try:
        return date.fromisoformat(valor.strip())
    except ValueError:
        raise ErroDeEntrada(f"{campo}: data ISO obrigatória") from None


def entrada_de_dict(dados: dict[str, Any]) -> Entrada:
    if not isinstance(dados, dict):
        raise ErroDeEntrada("entrada: objeto JSON obrigatório")
    permitidos = {"rodovia", "data_passagem", "tem_tag", "sentidos", "data_referencia"}
    extras = set(dados) - permitidos
    if extras:
        raise ErroDeEntrada(f"entrada: campo não aceito: {sorted(extras)[0]}")
    rodovia = dados.get("rodovia")
    if rodovia not in RODOVIAS:
        raise ErroDeEntrada(f"rodovia: valor obrigatório entre {', '.join(RODOVIAS)}")
    tem_tag = dados.get("tem_tag")
    if not isinstance(tem_tag, bool):
        raise ErroDeEntrada("tem_tag: booleano obrigatório")
    sentidos = dados.get("sentidos", 1)
    if isinstance(sentidos, bool) or not isinstance(sentidos, int) or not 1 <= sentidos <= 4:
        raise ErroDeEntrada("sentidos: inteiro de 1 a 4 obrigatório")
    referencia = dados.get("data_referencia")
    return Entrada(
        rodovia=str(rodovia),
        data_passagem=_data(dados.get("data_passagem"), "data_passagem"),
        tem_tag=tem_tag,
        sentidos=sentidos,
        data_referencia=_data(referencia, "data_referencia") if referencia else None,
    )


def consultar(entrada: Entrada, hoje: date | None = None) -> dict[str, Any]:
    referencia = entrada.data_referencia or hoje or date.today()
    vencimento = entrada.data_passagem + timedelta(days=PRAZO_DIAS)
    dias_restantes = (vencimento - referencia).days
    avisos: list[str] = []

    if entrada.rodovia == "cabine-tradicional":
        situacao = "pago-na-cabine"
        explicacao = (
            "Rodovia com cabine tradicional cobra na passagem: não há prazo "
            "silencioso de 30 dias nem multa por esquecimento neste recorte."
        )
        valor_centavos: int | None = None
        vencimento_saida: str | None = None
        dias_saida: int | None = None
    elif entrada.tem_tag:
        situacao = "cobrado-na-tag"
        explicacao = (
            "Com tag ativa, a passagem free flow é cobrada na fatura da tag. "
            "Confira a fatura: o prazo de 30 dias é de quem não tem tag."
        )
        valor_centavos = (
            VALOR_ANCHIETA_IMIGRANTES_CENTAVOS * entrada.sentidos
            if entrada.rodovia == "anchieta-imigrantes"
            else None
        )
        vencimento_saida = None
        dias_saida = None
    else:
        if dias_restantes > 0:
            situacao = "dentro-do-prazo"
        elif dias_restantes == 0:
            situacao = "vence-hoje"
        else:
            situacao = "vencido-multa"
        explicacao = (
            "Sem tag, a passagem free flow tem 30 dias para pagar pelo canal "
            "oficial da concessionária. Depois do vencimento, a multa é de "
            "R$ 195,23 e cinco pontos na carteira."
        )
        valor_centavos = (
            VALOR_ANCHIETA_IMIGRANTES_CENTAVOS * entrada.sentidos
            if entrada.rodovia == "anchieta-imigrantes"
            else None
        )
        vencimento_saida = vencimento.isoformat()
        dias_saida = dias_restantes

    if entrada.rodovia == "outra-free-flow":
        avisos.append(
            "Valor de referência não publicado neste recorte para outra "
            "rodovia free flow: confira o valor no canal oficial da "
            "concessionária. O prazo de 30 dias e a multa citados são os do "
            "Sistema Anchieta-Imigrantes na fonte declarada."
        )
    if entrada.rodovia == "anchieta-imigrantes" and entrada.data_passagem < FREE_FLOW_DESDE:
        avisos.append(
            "Passagem anterior a 01/12/2026, início do free flow no Sistema "
            "Anchieta-Imigrantes na fonte: confira se a cobrança era por cabine."
        )
    if situacao == "vencido-multa":
        avisos.append(
            "Prazo vencido na data de referência: regularize pelo canal "
            "oficial e confira a multa aplicada, sem pagar boleto de "
            "remetente desconhecido."
        )

    lembretes = []
    if vencimento_saida is not None and situacao in ("dentro-do-prazo", "vence-hoje"):
        for dias_antes in (7, 1, 0):
            quando = vencimento - timedelta(days=dias_antes)
            if quando >= referencia:
                lembretes.append(
                    {
                        "data": quando.isoformat(),
                        "texto": (
                            f"Pedágio free flow vence em {vencimento.isoformat()}: "
                            "pague pelo canal oficial da concessionária."
                        ),
                    }
                )

    return {
        "rodovia": entrada.rodovia,
        "rotulo_rodovia": ROTULO_RODOVIA[entrada.rodovia],
        "data_passagem": entrada.data_passagem.isoformat(),
        "tem_tag": entrada.tem_tag,
        "sentidos": entrada.sentidos,
        "data_referencia": referencia.isoformat(),
        "situacao": situacao,
        "explicacao": explicacao,
        "prazo_dias": PRAZO_DIAS,
        "vencimento": vencimento_saida,
        "dias_restantes": dias_saida,
        "valor_referencia_centavos": valor_centavos,
        "valor_referencia_reais": (
            None if valor_centavos is None else round(valor_centavos / 100, 2)
        ),
        "multa_centavos": MULTA_CENTAVOS,
        "multa_reais": round(MULTA_CENTAVOS / 100, 2),
        "multa_pontos": MULTA_PONTOS,
        "canal_oficial": (
            "Canal oficial da concessionária da rodovia, digitado por conta "
            "própria. Nunca pague por link de mensagem não solicitada."
        ),
        "lembretes_sugeridos": lembretes,
        "avisos": avisos,
        "fonte": FONTE,
        "versao_dados": VERSAO_DADOS,
        "nao_consulta_placa": True,
    }


_MUDANCAS = [
    {
        "versao": "2026.12.31",
        "data": "2026-12-31",
        "resumo": "Nascimento: prazo de 30 dias, multa e lembretes do free flow.",
    },
]


def mudancas_desde(desde: str | None) -> dict[str, Any]:
    if desde is not None and not isinstance(desde, str):
        raise ErroDeEntrada("desde: versão AAAA.MM.DD obrigatória")
    itens = [m for m in _MUDANCAS if desde is None or m["versao"] > desde]
    return {"desde": desde, "versao_dados": VERSAO_DADOS, "mudancas": itens}
