from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .backtest import backtest_rules
from .config import settings
from .exchange import BinanceClient, utc_now_iso
from .indicators import add_indicators
from .signals import generate_signal
from .storage import CandleStore


app = FastAPI(title="Crypto Signal API", version="0.1.0")
client = BinanceClient()
store = CandleStore()
static_dir = Path(__file__).resolve().parent / "static"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "time": utc_now_iso()}


@app.post("/fetch/{symbol}")
def fetch(symbol: str, interval: str = settings.default_interval, limit: int = Query(500, ge=1, le=1000)) -> dict[str, object]:
    candles = client.fetch_klines(symbol, interval, limit)
    inserted = store.upsert_candles(candles)
    return {"symbol": symbol.upper(), "interval": interval, "candles": inserted}


@app.get("/signal/{symbol}")
def signal(symbol: str, interval: str = settings.default_interval, limit: int = Query(500, ge=200, le=2000)) -> dict[str, object]:
    candles = store.load_candles(symbol, interval, limit)
    if candles.empty:
        raise HTTPException(status_code=404, detail="No candles found. Fetch data first.")
    result = generate_signal(add_indicators(candles))
    return asdict(result)


@app.get("/recommendations")
def recommendations(
    symbols: str = Query("BTCUSDT,ETHUSDT,BNBUSDT,SOLUSDT,XRPUSDT"),
    interval: str = settings.default_interval,
    limit: int = Query(500, ge=250, le=1000),
) -> dict[str, object]:
    results = []
    for raw_symbol in symbols.split(","):
        symbol = raw_symbol.strip().upper()
        if not symbol:
            continue
        try:
            fetched = client.fetch_klines(symbol, interval, limit)
            store.upsert_candles(fetched)
            result = generate_signal(add_indicators(fetched))
            results.append(asdict(result))
        except Exception as exc:
            results.append({"symbol": symbol, "error": str(exc)})

    valid = [item for item in results if "error" not in item]
    actionable = [item for item in valid if item["signal"] != "HOLD"]
    ranked = sorted(
        actionable or valid,
        key=lambda item: (item["confidence"], item["target_return_pct"], item["reward_to_risk"]),
        reverse=True,
    )
    best = ranked[0] if ranked else None
    return {"interval": interval, "best": best, "results": results}


@app.get("/candles/{symbol}")
def candles(symbol: str, interval: str = settings.default_interval, limit: int = Query(120, ge=20, le=1000)) -> dict[str, object]:
    frame = store.load_candles(symbol, interval, limit)
    if frame.empty:
        raise HTTPException(status_code=404, detail="No candles found. Fetch data first.")
    payload = frame.copy()
    payload["open_time"] = payload["open_time"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    payload["close_time"] = payload["close_time"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "symbol": symbol.upper(),
        "interval": interval,
        "candles": payload.to_dict(orient="records"),
    }


@app.get("/backtest/{symbol}")
def backtest(symbol: str, interval: str = settings.default_interval, limit: int = Query(1000, ge=250, le=5000)) -> dict[str, object]:
    candles = store.load_candles(symbol, interval, limit)
    if candles.empty:
        raise HTTPException(status_code=404, detail="No candles found. Fetch data first.")
    return asdict(backtest_rules(candles))
