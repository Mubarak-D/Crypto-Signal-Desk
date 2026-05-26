from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import pandas as pd
import requests

from .config import settings


BINANCE_COLUMNS = [
    "open_time",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "close_time",
    "quote_asset_volume",
    "number_of_trades",
    "taker_buy_base_volume",
    "taker_buy_quote_volume",
    "ignore",
]


@dataclass(frozen=True)
class BinanceClient:
    base_url: str = settings.binance_base_url
    timeout_seconds: int = 15

    def fetch_klines(self, symbol: str, interval: str, limit: int = 500) -> pd.DataFrame:
        url = f"{self.base_url.rstrip('/')}/api/v3/klines"
        response = requests.get(
            url,
            params={"symbol": symbol.upper(), "interval": interval, "limit": limit},
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        return klines_to_frame(response.json(), symbol.upper(), interval)


def klines_to_frame(rows: list[list[Any]], symbol: str, interval: str) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=BINANCE_COLUMNS)
    numeric_columns = ["open", "high", "low", "close", "volume"]
    frame[numeric_columns] = frame[numeric_columns].astype(float)
    frame["open_time"] = pd.to_datetime(frame["open_time"], unit="ms", utc=True)
    frame["close_time"] = pd.to_datetime(frame["close_time"], unit="ms", utc=True)
    frame["symbol"] = symbol
    frame["interval"] = interval
    return frame[["symbol", "interval", "open_time", "open", "high", "low", "close", "volume", "close_time"]]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
