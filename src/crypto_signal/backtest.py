from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .indicators import add_indicators
from .signals import generate_signal


@dataclass(frozen=True)
class BacktestResult:
    trades: int
    wins: int
    losses: int
    accuracy: float
    average_return_pct: float


def backtest_rules(candles: pd.DataFrame, lookback: int = 220) -> BacktestResult:
    if len(candles) <= lookback + 1:
        raise ValueError(f"Need more than {lookback + 1} candles for backtesting.")

    returns: list[float] = []
    wins = 0
    losses = 0

    for index in range(lookback, len(candles) - 1):
        window = add_indicators(candles.iloc[: index + 1])
        signal = generate_signal(window)
        if signal.signal == "HOLD":
            continue

        current_close = candles.iloc[index]["close"]
        next_close = candles.iloc[index + 1]["close"]
        direction = 1 if signal.signal == "BUY" else -1
        result_pct = ((next_close - current_close) / current_close) * 100 * direction
        returns.append(float(result_pct))
        if result_pct > 0:
            wins += 1
        else:
            losses += 1

    trades = wins + losses
    accuracy = round((wins / trades) * 100, 2) if trades else 0.0
    average_return_pct = round(sum(returns) / trades, 4) if trades else 0.0
    return BacktestResult(trades=trades, wins=wins, losses=losses, accuracy=accuracy, average_return_pct=average_return_pct)
