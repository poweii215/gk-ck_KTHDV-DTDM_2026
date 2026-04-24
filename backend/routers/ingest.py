from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from core.db import get_conn
from typing import List, Optional
from datetime import datetime
import requests
import time

BINANCE_API_URL = "https://api.binance.com/api/v3/klines"

router = APIRouter(prefix="/ingest", tags=["Ingest"])

# Lazy connection
_conn = None

def get_db_conn():
    """Get or create DB connection lazily"""
    global _conn
    if _conn is None:
        _conn = get_conn()
    return _conn


# =========================
# MODEL
# =========================
class CandleData(BaseModel):
    symbol: str = Field(..., min_length=1)
    open: float
    high: float
    low: float
    close: float
    volume: float
    timestamp: int


# =========================
# INSERT (APPEND ONLY)
# =========================
def insert_candles_to_db(candles: List[CandleData]):
    if not candles:
        return 0

    try:
        conn = get_db_conn()
        if conn is None:
            print("[DB] Database unavailable (rate limited)")
            return 0

        data = [
            (
                d.symbol.upper(),
                d.open,
                d.high,
                d.low,
                d.close,
                d.volume,
                datetime.utcfromtimestamp(d.timestamp / 1000.0)
            )
            for d in candles
        ]

        with conn.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO main.default.stock_prices
                (symbol, open, high, low, close, volume, date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, data)

        conn.commit()
        print(f"[DB] inserted: {len(data)}")

    except Exception as e:
        print("[DB ERROR]", repr(e))


# =========================
# GET LATEST (FIX TIMEZONE SAFE)
# =========================
def get_latest_timestamp(symbol: str):
    conn = get_db_conn()
    if conn is None:
        return None

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT MAX(date)
            FROM main.default.stock_prices
            WHERE symbol = ?
        """, (symbol.upper(),))

        result = cursor.fetchone()

        if not result or not result[0]:
            return None

        dt = result[0]

        # remove timezone issues
        if hasattr(dt, "tzinfo") and dt.tzinfo is not None:
            dt = dt.replace(tzinfo=None)

        return dt


@router.get("/fetch")
def fetch_symbol(symbol: str, interval: str = "1h", limit: int = 120):

    try:
        res = requests.get(
            BINANCE_API_URL,
            params={
                "symbol": symbol.upper(),
                "interval": interval,
                "limit": limit
            },
            timeout=10
        )

        res.raise_for_status()
        klines = res.json()

        candles = [
            CandleData(
                symbol=symbol.upper(),
                open=float(k[1]),
                high=float(k[2]),
                low=float(k[3]),
                close=float(k[4]),
                volume=float(k[5]),
                timestamp=int(k[0])
            )
            for k in klines
        ]

        insert_candles_to_db(candles)

        return {
            "symbol": symbol,
            "inserted": len(candles)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
@router.get("/fetch_all") 
def fetch_all(): 
    """ Fetch 5 ngày cho tất cả symbols (chạy 1 lần) """ 
    symbols = [ "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT",
                    "XRPUSDT", "ADAUSDT", "DOGEUSDT", "LTCUSDT", "DOTUSDT" ] 
    results = []
    for s in symbols: 
        try: 
            r = fetch_symbol(symbol=s) 
            results.append({s: r["inserted"]}) 
        except Exception as e: 
            results.append({s: str(e)}) 
    return {"status": "done", "results": results} 


# =========================
# SYNC (INCREMENTAL CORE FIX)
# =========================
@router.get("/sync")
def sync_symbol(symbol: str, interval: str = "1h"):

    latest = get_latest_timestamp(symbol)

    params = {
        "symbol": symbol.upper(),
        "interval": interval,
        "limit": 1000
    }

    now_ms = int(time.time() * 1000)

    # =========================
    # CORE FIX LOGIC
    # =========================
    if latest:
        latest_ms = int(latest.timestamp() * 1000)

        # safety: prevent future timestamp bug
        if latest_ms > now_ms:
            print("[WARN] DB timestamp invalid → reset")
            latest_ms = now_ms - 1000

        params["startTime"] = latest_ms + 1

    else:
        # first load fallback
        params["startTime"] = now_ms - 7 * 24 * 60 * 60 * 1000

    res = requests.get(BINANCE_API_URL, params=params, timeout=10)
    res.raise_for_status()
    klines = res.json()

    print(f"[SYNC] {symbol} fetched:", len(klines))
    print("[DEBUG startTime]", params["startTime"])

    candles = [
        CandleData(
            symbol=symbol.upper(),
            open=float(k[1]),
            high=float(k[2]),
            low=float(k[3]),
            close=float(k[4]),
            volume=float(k[5]),
            timestamp=int(k[0])
        )
        for k in klines
    ]

    insert_candles_to_db(candles)

    return {
        "symbol": symbol,
        "fetched": len(candles)
    }


# =========================
# SYNC ALL (INCREMENTAL)
# =========================
@router.get("/sync_all")
def sync_all():

    symbols = [
        "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT",
        "ADAUSDT", "DOGEUSDT", "LTCUSDT", "DOTUSDT"
    ]

    results = []

    for s in symbols:
        try:
            r = sync_symbol(symbol=s)
            results.append({
                "symbol": s,
                "fetched": r["fetched"]
            })
        except Exception as e:
            results.append({
                "symbol": s,
                "error": str(e)
            })

    return {
        "status": "done",
        "mode": "incremental_from_db",
        "results": results
    }


# =========================
# CLEAR DATA
# =========================
@router.delete("/clear")
def clear_data(symbol: Optional[str] = None):

    try:
        conn = get_db_conn()
        if conn is None:
            raise HTTPException(status_code=503, detail="Database unavailable (rate limited)")

        with conn.cursor() as cursor:
            if symbol:
                cursor.execute(
                    "DELETE FROM main.default.stock_prices WHERE symbol = ?",
                    (symbol.upper(),)
                )
            else:
                cursor.execute("TRUNCATE TABLE main.default.stock_prices")

        conn.commit()

        return {"status": "success"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))