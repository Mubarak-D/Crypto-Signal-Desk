from __future__ import annotations

import numpy as np
import pandas as pd


def add_indicators(candles: pd.DataFrame) -> pd.DataFrame:
    frame = candles.copy()
    close = frame["close"]
    high = frame["high"]
    low = frame["low"]
    volume = frame["volume"]

    frame["ema_9"] = close.ewm(span=9, adjust=False).mean()
    frame["ema_21"] = close.ewm(span=21, adjust=False).mean()
    frame["ema_200"] = close.ewm(span=200, adjust=False).mean()

    ema_12 = close.ewm(span=12, adjust=False).mean()
    ema_26 = close.ewm(span=26, adjust=False).mean()
    frame["macd"] = ema_12 - ema_26
    frame["macd_signal"] = frame["macd"].ewm(span=9, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    frame["rsi"] = 100 - (100 / (1 + rs))

    rsi_min = frame["rsi"].rolling(14).min()
    rsi_max = frame["rsi"].rolling(14).max()
    frame["stoch_rsi"] = (frame["rsi"] - rsi_min) / (rsi_max - rsi_min).replace(0, np.nan)

    middle = close.rolling(20).mean()
    std = close.rolling(20).std()
    frame["bb_mid"] = middle
    frame["bb_upper"] = middle + (2 * std)
    frame["bb_lower"] = middle - (2 * std)

    previous_close = close.shift(1)
    true_range = pd.concat(
        [(high - low), (high - previous_close).abs(), (low - previous_close).abs()],
        axis=1,
    ).max(axis=1)
    frame["atr"] = true_range.rolling(14).mean()

    direction = np.sign(close.diff()).fillna(0)
    frame["obv"] = (direction * volume).cumsum()
    typical_price = (high + low + close) / 3
    frame["vwap"] = (typical_price * volume).cumsum() / volume.cumsum().replace(0, np.nan)

    return frame
