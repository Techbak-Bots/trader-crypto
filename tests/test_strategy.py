from src.strategy import evaluate_momentum


def _kline(close, volume):
    # formato da Binance: [open_time, open, high, low, close, volume, ...]
    return [0, close, close, close, close, volume]


def test_detecta_alta_com_pico_de_volume():
    klines = [_kline(100, 10)] * 7 + [_kline(110, 50)]
    sig = evaluate_momentum("XUSDT", klines, min_price_change_pct=8, min_volume_spike_ratio=2)
    assert sig is not None
    assert sig.symbol == "XUSDT"
    assert round(sig.price_change_pct, 2) == 10.0
    assert sig.volume_spike_ratio == 5.0
    assert sig.last_price == 110


def test_ignora_alta_sem_volume():
    klines = [_kline(100, 10)] * 7 + [_kline(110, 11)]
    assert evaluate_momentum("XUSDT", klines, 8, 2) is None


def test_ignora_volume_sem_alta():
    klines = [_kline(100, 10)] * 7 + [_kline(103, 50)]
    assert evaluate_momentum("XUSDT", klines, 8, 2) is None


def test_ignora_queda():
    klines = [_kline(100, 10)] * 7 + [_kline(80, 50)]
    assert evaluate_momentum("XUSDT", klines, 8, 2) is None


def test_poucos_candles_ou_preco_zero():
    assert evaluate_momentum("XUSDT", [_kline(100, 1)] * 2, 8, 2) is None
    assert evaluate_momentum("XUSDT", [_kline(0, 1), _kline(1, 1), _kline(2, 9)], 8, 2) is None
