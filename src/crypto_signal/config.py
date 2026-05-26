from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_path: str = os.getenv("DATABASE_PATH", "crypto_signals.sqlite3")
    binance_base_url: str = os.getenv("BINANCE_BASE_URL", "https://api.binance.com")
    default_symbol: str = os.getenv("DEFAULT_SYMBOL", "BTCUSDT")
    default_interval: str = os.getenv("DEFAULT_INTERVAL", "15m")


settings = Settings()
