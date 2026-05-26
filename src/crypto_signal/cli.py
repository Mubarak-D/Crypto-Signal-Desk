from __future__ import annotations

import argparse
from dataclasses import asdict
import json

from .backtest import backtest_rules
from .config import settings
from .exchange import BinanceClient
from .indicators import add_indicators
from .signals import generate_signal
from .storage import CandleStore


def main() -> None:
    parser = argparse.ArgumentParser(description="Crypto signal MVP")
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch_parser = subparsers.add_parser("fetch")
    fetch_parser.add_argument("--symbol", default=settings.default_symbol)
    fetch_parser.add_argument("--interval", default=settings.default_interval)
    fetch_parser.add_argument("--limit", type=int, default=500)

    signal_parser = subparsers.add_parser("signal")
    signal_parser.add_argument("--symbol", default=settings.default_symbol)
    signal_parser.add_argument("--interval", default=settings.default_interval)
    signal_parser.add_argument("--limit", type=int, default=500)

    backtest_parser = subparsers.add_parser("backtest")
    backtest_parser.add_argument("--symbol", default=settings.default_symbol)
    backtest_parser.add_argument("--interval", default=settings.default_interval)
    backtest_parser.add_argument("--limit", type=int, default=1000)

    args = parser.parse_args()
    store = CandleStore()

    if args.command == "fetch":
        candles = BinanceClient().fetch_klines(args.symbol, args.interval, args.limit)
        count = store.upsert_candles(candles)
        print(json.dumps({"symbol": args.symbol.upper(), "interval": args.interval, "candles": count}, indent=2))
        return

    candles = store.load_candles(args.symbol, args.interval, args.limit)
    if candles.empty:
        raise SystemExit("No candles found. Run the fetch command first.")

    if args.command == "signal":
        print(json.dumps(asdict(generate_signal(add_indicators(candles))), indent=2))
        return

    if args.command == "backtest":
        print(json.dumps(asdict(backtest_rules(candles)), indent=2))


if __name__ == "__main__":
    main()
