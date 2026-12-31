"""ESP-14: tabela de decisão do prazo por tag, rodovia e data.

Condições: tem tag ou não, free flow ou cabine, referência antes, no
dia ou depois do vencimento. Colunas viáveis declaradas abaixo.
"""

from datetime import date

from pedagio_sem_cabine_api.core.prazo import Entrada, consultar


def _entrada(rodovia: str, tem_tag: bool, referencia: date) -> Entrada:
    return Entrada(
        rodovia=rodovia,
        data_passagem=date(2026, 12, 26),
        tem_tag=tem_tag,
        data_referencia=referencia,
    )


def test_sem_tag_antes_do_vencimento_dentro_do_prazo() -> None:
    r = consultar(_entrada("anchieta-imigrantes", False, date(2027, 1, 10)))
    assert r["situacao"] == "dentro-do-prazo"


def test_sem_tag_depois_do_vencimento_multa() -> None:
    r = consultar(_entrada("anchieta-imigrantes", False, date(2027, 2, 1)))
    assert r["situacao"] == "vencido-multa"


def test_com_tag_e_cabine_sem_prazo_silencioso() -> None:
    tag = consultar(_entrada("anchieta-imigrantes", True, date(2027, 2, 1)))
    assert tag["situacao"] == "cobrado-na-tag"
    cabine = consultar(_entrada("cabine-tradicional", False, date(2027, 2, 1)))
    assert cabine["situacao"] == "pago-na-cabine"
