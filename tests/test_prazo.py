from datetime import date

import pytest

from pedagio_sem_cabine_api.core.prazo import (
    Entrada,
    ErroDeEntrada,
    consultar,
    entrada_de_dict,
    mudancas_desde,
)


def _entrada(**kw):  # type: ignore[no-untyped-def]
    base = {
        "rodovia": "anchieta-imigrantes",
        "data_passagem": "2026-12-26",
        "tem_tag": False,
        "sentidos": 2,
        "data_referencia": "2026-12-31",
    }
    base.update(kw)
    return entrada_de_dict(base)


def test_sem_tag_dentro_do_prazo_com_vencimento_e_lembretes() -> None:
    r = consultar(_entrada())
    assert r["situacao"] == "dentro-do-prazo"
    assert r["vencimento"] == "2027-01-25"
    assert r["dias_restantes"] == 25
    assert r["valor_referencia_centavos"] == 4060
    assert r["valor_referencia_reais"] == 40.6
    assert r["multa_centavos"] == 19523
    assert r["multa_pontos"] == 5
    assert len(r["lembretes_sugeridos"]) == 3
    assert r["nao_consulta_placa"] is True


def test_vence_hoje_e_vencido() -> None:
    hoje = consultar(_entrada(data_referencia="2027-01-25"))
    assert hoje["situacao"] == "vence-hoje"
    assert hoje["dias_restantes"] == 0
    vencido = consultar(_entrada(data_referencia="2027-01-26"))
    assert vencido["situacao"] == "vencido-multa"
    assert vencido["dias_restantes"] == -1
    assert vencido["lembretes_sugeridos"] == []
    assert any("vencido" in a.lower() for a in vencido["avisos"])


def test_com_tag_e_cabine_sem_vencimento() -> None:
    tag = consultar(_entrada(tem_tag=True))
    assert tag["situacao"] == "cobrado-na-tag"
    assert tag["vencimento"] is None
    assert tag["valor_referencia_centavos"] == 4060
    cabine = consultar(_entrada(rodovia="cabine-tradicional"))
    assert cabine["situacao"] == "pago-na-cabine"
    assert cabine["valor_referencia_centavos"] is None


def test_outra_free_flow_valor_null_com_aviso() -> None:
    r = consultar(_entrada(rodovia="outra-free-flow"))
    assert r["valor_referencia_centavos"] is None
    assert r["valor_referencia_reais"] is None
    assert any("não publicado" in a for a in r["avisos"])
    assert r["vencimento"] == "2027-01-25"


def test_passagem_anterior_ao_free_flow_avisa() -> None:
    r = consultar(_entrada(data_passagem="2026-11-20", data_referencia="2026-11-21"))
    assert any("anterior a 01/12/2026" in a for a in r["avisos"])


def test_entrada_direta_e_referencia_padrao() -> None:
    entrada = Entrada(
        rodovia="anchieta-imigrantes",
        data_passagem=date(2026, 12, 26),
        tem_tag=False,
    )
    r = consultar(entrada, hoje=date(2026, 12, 31))
    assert r["data_referencia"] == "2026-12-31"
    assert r["sentidos"] == 1


@pytest.mark.parametrize(
    "mudancas",
    [
        {"rodovia": "desconhecida"},
        {"data_passagem": "26/12/2026"},
        {"data_passagem": 20261226},
        {"tem_tag": "nao"},
        {"sentidos": 0},
        {"sentidos": 5},
        {"sentidos": True},
        {"placa": "ABC1D23"},
        {"data_referencia": "ontem"},
    ],
)
def test_entrada_invalida(mudancas: dict) -> None:  # type: ignore[type-arg]
    with pytest.raises(ErroDeEntrada):
        _entrada(**mudancas)


def test_entrada_nao_objeto() -> None:
    with pytest.raises(ErroDeEntrada):
        entrada_de_dict("texto")  # type: ignore[arg-type]


def test_mudancas_desde() -> None:
    assert len(mudancas_desde(None)["mudancas"]) == 1
    assert mudancas_desde("2026.12.31")["mudancas"] == []
    with pytest.raises(ErroDeEntrada):
        mudancas_desde(123)  # type: ignore[arg-type]
