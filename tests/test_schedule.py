from datetime import datetime
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from src import schedule

TZ = ZoneInfo("America/Sao_Paulo")


def test_parse_run_at_ordena_e_remove_duplicados():
    assert [f"{t:%H:%M}" for t in schedule.parse_run_at(["12:00", "7:00", "12:00"])] == ["07:00", "12:00"]


@pytest.mark.parametrize("bad", ["25:00", "12:60", "abc", "1200"])
def test_parse_run_at_invalido(bad):
    with pytest.raises(ValueError):
        schedule.parse_run_at([bad])


def test_parse_days():
    assert schedule.parse_days("mon-fri") == {0, 1, 2, 3, 4}
    assert schedule.parse_days("mon,wed, fri") == {0, 2, 4}
    assert schedule.parse_days("sat-mon") == {5, 6, 0}
    with pytest.raises(ValueError):
        schedule.parse_days("xyz")


def test_fuso_invalido():
    with pytest.raises(ValueError):
        schedule.validate_timezone("Marte/Olympus")


def _cfg(**kw):
    base = dict(
        run_at=["08:00", "18:30"], days="mon-fri", lookback_hours=12,
        max_lookback_hours=96, timezone="America/Sao_Paulo",
    )
    base.update(kw)
    return SimpleNamespace(**base)


def test_sem_run_at_usa_lookback_fixo():
    assert schedule.effective_lookback_hours(_cfg(run_at=[])) == 12


def test_segunda_cobre_o_fim_de_semana():
    # segunda 08:00 -> ciclo anterior foi sexta 18:30 (61,5h) + 1h de folga
    now = datetime(2026, 12, 14, 8, 0, tzinfo=TZ)  # segunda-feira
    assert schedule.effective_lookback_hours(_cfg(), now) == 63


def test_respeita_limite_maximo():
    now = datetime(2026, 12, 14, 8, 0, tzinfo=TZ)
    assert schedule.effective_lookback_hours(_cfg(max_lookback_hours=24), now) == 24


def test_nunca_menor_que_lookback_minimo():
    # 18:30 do mesmo dia: anterior foi 08:00 (10,5h -> 12h) e o mínimo é 24
    now = datetime(2026, 12, 15, 18, 30, tzinfo=TZ)
    assert schedule.effective_lookback_hours(_cfg(lookback_hours=24), now) == 24
