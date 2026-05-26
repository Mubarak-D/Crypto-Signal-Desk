from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .config import settings


SCHEMA = """
CREATE TABLE IF NOT EXISTS candles (
    symbol TEXT NOT NULL,
    interval TEXT NOT NULL,
    open_time TEXT NOT NULL,
    open REAL NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    close REAL NOT NULL,
    volume REAL NOT NULL,
    close_time TEXT NOT NULL,
    PRIMARY KEY (symbol, interval, open_time)
);
"""


class CandleStore:
    def __init__(self, database_path: str = settings.database_path) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.database_path)

    def _init_schema(self) -> None:
        with self.connect() as connection:
            connection.execute(SCHEMA)

    def upsert_candles(self, candles: pd.DataFrame) -> int:
        if candles.empty:
            return 0

        records = candles.copy()
        records["open_time"] = records["open_time"].astype(str)
        records["close_time"] = records["close_time"].astype(str)

        sql = """
        INSERT INTO candles (symbol, interval, open_time, open, high, low, close, volume, close_time)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(symbol, interval, open_time) DO UPDATE SET
            open=excluded.open,
            high=excluded.high,
            low=excluded.low,
            close=excluded.close,
            volume=excluded.volume,
            close_time=excluded.close_time;
        """
        values = records[["symbol", "interval", "open_time", "open", "high", "low", "close", "volume", "close_time"]]
        with self.connect() as connection:
            connection.executemany(sql, values.itertuples(index=False, name=None))
        return len(records)

    def load_candles(self, symbol: str, interval: str, limit: int = 1000) -> pd.DataFrame:
        sql = """
        SELECT symbol, interval, open_time, open, high, low, close, volume, close_time
        FROM candles
        WHERE symbol = ? AND interval = ?
        ORDER BY open_time DESC
        LIMIT ?;
        """
        with self.connect() as connection:
            frame = pd.read_sql_query(sql, connection, params=(symbol.upper(), interval, limit))
        if frame.empty:
            return frame
        frame["open_time"] = pd.to_datetime(frame["open_time"], utc=True)
        frame["close_time"] = pd.to_datetime(frame["close_time"], utc=True)
        return frame.sort_values("open_time").reset_index(drop=True)
