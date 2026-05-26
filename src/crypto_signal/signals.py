from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Vote:
    name: str
    score: int
    reason: str


@dataclass(frozen=True)
class SignalResult:
    symbol: str
    interval: str
    signal: str
    best_option: str
    action_note: str
    confidence: float
    close: float
    entry: float
    stop_loss: float
    take_profit: float
    target_return_pct: float
    risk_pct: float
    reward_to_risk: float
    votes: list[Vote]


def generate_signal(indicators: pd.DataFrame) -> SignalResult:
    if len(indicators) < 200:
        raise ValueError("At least 200 candles are recommended for stable indicators.")

    latest = indicators.dropna().iloc[-1]
    previous = indicators.dropna().iloc[-2]
    votes = [
        _ema_vote(latest),
        _macd_vote(latest),
        _rsi_vote(latest),
        _stoch_rsi_vote(latest),
        _bollinger_vote(latest),
        _obv_vote(latest, previous),
        _vwap_vote(latest),
    ]
    raw_score = sum(vote.score for vote in votes)
    max_score = len(votes)
    confidence = round(abs(raw_score) / max_score * 100, 2)

    if confidence < 35:
        signal = "HOLD"
    elif raw_score > 0:
        signal = "BUY"
    elif raw_score < 0:
        signal = "SELL"
    else:
        signal = "HOLD"

    close = float(latest["close"])
    atr = float(latest["atr"]) if pd.notna(latest["atr"]) else close * 0.015
    stop_loss = close - (1.5 * atr) if signal == "BUY" else close + (1.5 * atr)
    take_profit = close + (3 * atr) if signal == "BUY" else close - (3 * atr)
    if signal == "HOLD":
        stop_loss = close
        take_profit = close
        best_option = "WAIT"
        action_note = "No clean buy or sell setup. Wait for stronger agreement."
    elif signal == "BUY":
        best_option = "BUY / LONG"
        action_note = "Buy setup: consider entry near current price if risk rules fit."
    else:
        best_option = "SELL / SHORT"
        action_note = "Sell setup: consider short entry near current price if risk rules fit."

    target_return_pct = _move_pct(close, take_profit, signal)
    risk_pct = _move_pct(close, stop_loss, "SELL" if signal == "BUY" else "BUY")
    reward_to_risk = round(target_return_pct / risk_pct, 2) if risk_pct else 0.0

    return SignalResult(
        symbol=str(latest["symbol"]),
        interval=str(latest["interval"]),
        signal=signal,
        best_option=best_option,
        action_note=action_note,
        confidence=confidence,
        close=round(close, 8),
        entry=round(close, 8),
        stop_loss=round(stop_loss, 8),
        take_profit=round(take_profit, 8),
        target_return_pct=target_return_pct,
        risk_pct=risk_pct,
        reward_to_risk=reward_to_risk,
        votes=votes,
    )


def _move_pct(entry: float, target: float, signal: str) -> float:
    if signal == "HOLD" or entry == 0:
        return 0.0
    if signal == "BUY":
        return round(((target - entry) / entry) * 100, 3)
    return round(((entry - target) / entry) * 100, 3)


def _ema_vote(row: pd.Series) -> Vote:
    bullish = row["ema_9"] > row["ema_21"] > row["ema_200"]
    bearish = row["ema_9"] < row["ema_21"] < row["ema_200"]
    score = 1 if bullish else -1 if bearish else 0
    return Vote("ema_trend", score, "EMA 9/21/200 trend alignment")


def _macd_vote(row: pd.Series) -> Vote:
    score = 1 if row["macd"] > row["macd_signal"] else -1
    return Vote("macd", score, "MACD line versus signal line")


def _rsi_vote(row: pd.Series) -> Vote:
    if row["rsi"] < 35:
        return Vote("rsi", 1, "RSI near oversold")
    if row["rsi"] > 65:
        return Vote("rsi", -1, "RSI near overbought")
    return Vote("rsi", 0, "RSI neutral")


def _stoch_rsi_vote(row: pd.Series) -> Vote:
    if row["stoch_rsi"] < 0.2:
        return Vote("stoch_rsi", 1, "Stochastic RSI oversold")
    if row["stoch_rsi"] > 0.8:
        return Vote("stoch_rsi", -1, "Stochastic RSI overbought")
    return Vote("stoch_rsi", 0, "Stochastic RSI neutral")


def _bollinger_vote(row: pd.Series) -> Vote:
    if row["close"] < row["bb_lower"]:
        return Vote("bollinger", 1, "Close below lower Bollinger Band")
    if row["close"] > row["bb_upper"]:
        return Vote("bollinger", -1, "Close above upper Bollinger Band")
    return Vote("bollinger", 0, "Close inside Bollinger Bands")


def _obv_vote(row: pd.Series, previous: pd.Series) -> Vote:
    score = 1 if row["obv"] > previous["obv"] else -1 if row["obv"] < previous["obv"] else 0
    return Vote("obv", score, "OBV direction")


def _vwap_vote(row: pd.Series) -> Vote:
    score = 1 if row["close"] > row["vwap"] else -1
    return Vote("vwap", score, "Close versus VWAP")
