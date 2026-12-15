import json
import os
import time

DATA_DIR = "data"
LISTINGS_FILE = os.path.join(DATA_DIR, "listing_ages.json")
COOLDOWN_FILE = os.path.join(DATA_DIR, "cooldowns.json")


def _load(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(path: str, data: dict) -> None:
    """Grava num arquivo temporário e troca pelo definitivo (os.replace é
    atômico): uma queda no meio da escrita não deixa o JSON pela metade."""
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = f"{path}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(tmp, path)


def load_listing_times() -> dict[str, int]:
    return _load(LISTINGS_FILE)


def save_listing_times(times: dict[str, int]) -> None:
    _save(LISTINGS_FILE, times)


def load_cooldowns() -> dict[str, float]:
    return _load(COOLDOWN_FILE)


def is_on_cooldown(symbol: str, cooldown_hours: float) -> bool:
    cooldowns = load_cooldowns()
    last = cooldowns.get(symbol)
    if last is None:
        return False
    return (time.time() - last) < cooldown_hours * 3600


def mark_alerted(symbol: str) -> None:
    cooldowns = load_cooldowns()
    cooldowns[symbol] = time.time()
    _save(COOLDOWN_FILE, cooldowns)

