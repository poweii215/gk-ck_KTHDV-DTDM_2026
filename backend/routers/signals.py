from fastapi import APIRouter, HTTPException
from core.db import get_conn
import pandas as pd
import numpy as np

router = APIRouter(prefix="/api/signals", tags=["Signals"])

def calculate_technical_indicators(df):
    """Tính toán RSI, SMA và Bollinger Bands cơ bản"""
    if len(df) < 20:
        return None
    
    # Tính RSI (14)
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # Tính SMA
    df['sma_20'] = df['close'].rolling(window=20).mean()
    df['stddev'] = df['close'].rolling(window=20).std()
    
    # Bollinger Bands
    df['upper_band'] = df['sma_20'] + (df['stddev'] * 2)
    df['lower_band'] = df['sma_20'] - (df['stddev'] * 2)
    
    return df

def generate_signal_logic(row):
    """Logic quyết định tín hiệu dựa trên chỉ báo"""
    rsi = row['rsi']
    close = row['close']
    upper = row['upper_band']
    lower = row['lower_band']
    
    strength = 0.5 # Mặc định trung lập
    
    if rsi < 35 and close <= lower:
        signal = "BUY"
        strength = min(0.9, (40 - rsi) / 20 + 0.5) # RSI càng thấp strength càng cao
    elif rsi > 65 and close >= upper:
        signal = "SELL"
        strength = min(0.9, (rsi - 60) / 20 + 0.5)
    else:
        signal = "HOLD"
        strength = 0.3
        
    return signal, round(strength, 2)

@router.get("/{symbol}")
def get_signal(symbol: str):
    try:
        with get_conn() as conn:
            query = f"""
            SELECT date, close FROM main.default.silver_stock_prices 
            WHERE symbol = '{symbol}' ORDER BY date DESC LIMIT 50
            """
            df = pd.read_sql(query, conn)
            
            if df.empty or len(df) < 20:
                return {"symbol": symbol, "signal": "INSUFFICIENT_DATA", "strength": 0}
            
            # Đảo ngược để tính toán đúng thứ tự thời gian
            df = df.sort_values('date').reset_index(drop=True)
            df['close'] = df['close'].astype(float)
            
            df = calculate_technical_indicators(df)
            if df is None:
                return {"symbol": symbol, "signal": "ERROR", "strength": 0}
            
            latest_row = df.iloc[-1]
            signal, strength = generate_signal_logic(latest_row)
            
            return {
                "symbol": symbol,
                "price": round(latest_row['close'], 2),
                "signal": signal,
                "strength": strength,
                "indicators": {
                    "rsi": round(latest_row['rsi'], 2),
                    "sma_20": round(latest_row['sma_20'], 2)
                }
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def get_all_signals():
    """Lấy tín hiệu cho tất cả các mã phổ biến"""
    symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "AAPL", "TSLA"]
    results = []
    for s in symbols:
        try:
            results.append(get_signal(s))
        except:
            continue
    return {"signals": results}