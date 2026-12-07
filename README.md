# Crypto Signal Desk

A rules-based crypto signal engine with a backtester and a small web dashboard. It is a research tool, not financial advice. It does not predict prices or guarantee profit, and it does not place trades.

## Features

- Fetches OHLCV candles from Binance public market data and stores them in SQLite.
- Computes indicators locally with pandas and numpy.
- Seven indicator votes (EMA, MACD, RSI, Stochastic RSI, Bollinger Bands, OBV, VWAP) are weighted into a `BUY`, `SELL` or `HOLD` signal.
- Backtests the rules on historical candles, so each rule change can be measured.
- FastAPI endpoints and a browser dashboard served from `/`.
- A CLI for fetch, signal and backtest.
- Docker, Render and Netlify config for hosting.

## Tech stack

Python 3.11+, FastAPI, Uvicorn, pandas, numpy, requests, SQLite. The dashboard is plain HTML, CSS and JavaScript.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .

python -m crypto_signal.cli fetch --symbol BTCUSDT --interval 15m --limit 500
python -m crypto_signal.cli signal --symbol BTCUSDT --interval 15m
python -m crypto_signal.cli backtest --symbol BTCUSDT --interval 15m

uvicorn crypto_signal.api:app --reload
```

API routes: `GET /` (dashboard), `GET /health`, `POST /fetch/{symbol}`, `GET /signal/{symbol}`, `GET /recommendations`, `GET /candles/{symbol}`, `GET /backtest/{symbol}`. Most take `interval` and `limit` query parameters.

Environment variables (all optional): `DATABASE_PATH`, `BINANCE_BASE_URL`, `DEFAULT_SYMBOL`, `DEFAULT_INTERVAL`.

There are no automated tests yet.

## Hosting

- API: Render (Blueprint from `render.yaml`) or Railway, both using the `Dockerfile`. Health check path is `/health`.
- Dashboard only: Netlify can host `src/crypto_signal` as static files (see `netlify.toml`). Point `src/crypto_signal/static/config.js` at the API URL. Netlify cannot run the FastAPI backend.
- SQLite on free hosts is usually ephemeral. That is fine here because candles can be refetched. Use Postgres or TimescaleDB before storing real trading history.

## Project structure

```text
src/crypto_signal/
  api.py          FastAPI app
  backtest.py     historical validation
  cli.py          command line entry point
  config.py       settings from environment
  exchange.py     Binance data client
  indicators.py   technical indicators
  signals.py      weighted signal aggregator
  storage.py      SQLite candle store
  static/         browser dashboard
```

## Status

MVP. Planned next: more exchanges via CCXT, support and resistance scoring, saving generated signals for audit, a paper trading ledger, and ML only after the rules have stable backtest results.

Research, not financial advice.
