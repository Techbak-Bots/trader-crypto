import pytest

from src.news_analyst import _extract_json, _parse_report

VALIDO = (
    '{"panorama": "ok", "oportunidades": [{"ativo": "btc", "referencia_operacional": "btcusdt", '
    '"direcao": "ALTA", "horizonte": "1-3 dias", "confianca": 7, "catalisador": "c", '
    '"resumo": "r", "riscos": "x", "fontes": ["a", "b", "c", "d"]}]}'
)


def test_json_direto_e_com_cerca_de_codigo():
    assert _extract_json(VALIDO)["panorama"] == "ok"
    assert _extract_json(f"```json\n{VALIDO}\n```")["panorama"] == "ok"


def test_json_com_texto_solto_e_marcadores_de_citacao():
    raw = f"Segue o resultado:\n{VALIDO}\nFim.".replace('"ok"', '"ok 【2†L6-L10】"')
    assert _extract_json(raw)["panorama"] == "ok "


def test_sem_json_levanta_erro():
    with pytest.raises(ValueError):
        _extract_json("nada de json aqui")


def test_parse_report_normaliza_campos():
    rep = _parse_report(VALIDO, "crypto")
    assert rep.panorama == "ok"
    (o,) = rep.oportunidades
    assert (o.market, o.ativo, o.referencia_operacional, o.direcao) == ("crypto", "BTC", "BTCUSDT", "alta")
    assert o.confianca == 7
    assert o.fontes == ["a", "b", "c"]  # limitado a 3


def test_parse_report_ignora_item_malformado_e_ref_nula():
    raw = (
        '{"panorama": "", "oportunidades": [{"direcao": "alta"}, '
        '{"ativo": "PETR4", "referencia_operacional": "null", "confianca": 5}]}'
    )
    (o,) = _parse_report(raw, "b3").oportunidades
    assert o.ativo == "PETR4" and o.referencia_operacional is None
