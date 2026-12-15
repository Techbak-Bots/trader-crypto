import json
import os

from src import state


def test_cooldown_e_gravacao_atomica(tmp_path, monkeypatch):
    monkeypatch.setattr(state, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(state, "COOLDOWN_FILE", str(tmp_path / "cooldowns.json"))

    assert state.is_on_cooldown("XUSDT", 4) is False
    state.mark_alerted("XUSDT")
    assert state.is_on_cooldown("XUSDT", 4) is True
    assert state.is_on_cooldown("XUSDT", 0) is False
    assert state.is_on_cooldown("OUTRO", 4) is False

    assert "XUSDT" in json.loads((tmp_path / "cooldowns.json").read_text())
    assert not any(n.endswith(".tmp") for n in os.listdir(tmp_path))
