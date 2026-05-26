# Crypto Signal & Prediction System

MVP for a crypto signal engine. This first version focuses on the parts that should exist before ML:

- Fetch OHLCV candles from Binance public market data
- Store candles in SQLite
- Compute technical indicators locally
- Aggregate indicator votes into `BUY`, `SELL`, or `HOLD`
- Backtest the rules engine on historical candles
- Serve signals through FastAPI

This is not financial advice and it does not guarantee profit. The goal is to build a measurable system where every signal can be backtested and improved.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

Fetch candles:

```powershell
python -m crypto_signal.cli fetch --symbol BTCUSDT --interval 15m --limit 500
```

Generate a signal:

```powershell
python -m crypto_signal.cli signal --symbol BTCUSDT --interval 15m
```

Run a rules backtest:

```powershell
python -m crypto_signal.cli backtest --symbol BTCUSDT --interval 15m
```

Start the API:

```powershell
uvicorn crypto_signal.api:app --reload
```

Open:

- `GET /` dashboard UI
- `GET /health`
- `POST /fetch/BTCUSDT?interval=15m&limit=500`
- `GET /signal/BTCUSDT?interval=15m`
- `GET /recommendations?interval=15m&limit=500`
- `GET /candles/BTCUSDT?interval=15m&limit=120`
- `GET /backtest/BTCUSDT?interval=15m`

## Hosting

Recommended MVP host for the API: Render or Railway as a Python/Docker web service.

Netlify can host the static dashboard, but it cannot run this FastAPI backend as-is. Use Netlify for the frontend and Render/Railway for the API.

### Netlify Frontend

1. Deploy this repository on Netlify.
2. Netlify will read `netlify.toml`; if setting manually, use publish directory `src/crypto_signal`.
3. Host the API on Render or Railway.
4. Update `src/crypto_signal/static/config.js` so it points to the API URL:

```js
window.CRYPTO_SIGNAL_API_BASE_URL = "https://your-api-host.onrender.com";
```

For local FastAPI hosting, leave the value empty.

### Render

1. Push this folder to a GitHub repository.
2. In Render, choose **New > Blueprint** and select the repository.
3. Render will read `render.yaml` and create the web service.
4. After deploy, open the public Render URL. The dashboard is served from `/`.

Manual Render settings if you do not use the blueprint:

- Runtime: Docker
- Health check path: `/health`
- Start command: handled by `Dockerfile`
- Environment variables:
  - `DATABASE_PATH=/tmp/crypto_signals.sqlite3`
  - `DEFAULT_SYMBOL=BTCUSDT`
  - `DEFAULT_INTERVAL=15m`

### Railway

1. Push this folder to GitHub.
2. Create a Railway project from the repository.
3. Railway will detect the `Dockerfile`.
4. Add the same environment variables from the Render section.

SQLite data on free hosts is usually ephemeral. That is acceptable for this MVP because the app refetches candles, but use Postgres/TimescaleDB before saving real trading history.

## Project Shape

```text
src/crypto_signal/
  api.py          FastAPI app
  backtest.py     historical validation
  cli.py          command line entrypoint
  config.py       app settings
  exchange.py     Binance data client
  indicators.py   TA calculations
  signals.py      weighted signal aggregator
  storage.py      SQLite candle store
  static/         browser dashboard
```

## Next Build Steps

1. Add more exchanges via CCXT.
2. Add support/resistance and Fibonacci structure scoring.
3. Save generated signals for auditability.
4. Add a paper trading ledger.
5. Train ML only after the rules engine has stable backtest metrics.
