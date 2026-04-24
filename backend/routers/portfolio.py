from fastapi import APIRouter, HTTPException
from core.db import get_conn
import time


from routers.trading import get_price

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])

@router.get("/")
def get_portfolio():
    result = []
    total_value = 0
    total_pnl = 0
    
    try:
        with get_conn() as conn:
            with conn.cursor() as cursor:

                cursor.execute("USE CATALOG main")
                cursor.execute("USE SCHEMA default")
                cursor.execute("SELECT symbol, qty, avg_price FROM portfolio")
                rows = cursor.fetchall()
                
                if not rows:
                    return {
                        "stocks": [],
                        "total_value": 0,
                        "total_pnl": 0,
                        "message": "Portfolio is empty"
                    }

                for row in rows:
                    symbol = str(row[0])
                    qty = float(row[1]) if row[1] is not None else 0.0
                    avg_price = float(row[2]) if row[2] is not None else 0.0
                    

                    raw_price = get_price(cursor, symbol) 
                    

                    current_price = float(raw_price) if raw_price is not None else avg_price
                    
                    # TÍNH TOÁN LỜI LỖ
                    pnl = (current_price - avg_price) * qty
                    value = current_price * qty
                    
                    total_value += value
                    total_pnl += pnl
                    
                    # Tránh lỗi chia cho 0 nếu avg_price là 0
                    pnl_percent = ((current_price - avg_price) / avg_price * 100) if avg_price > 0 else 0
                    
                    result.append({
                        "symbol": symbol,
                        "qty": qty,
                        "avg_price": round(avg_price, 2),
                        "current_price": round(current_price, 2),
                        "value": round(value, 2),
                        "pnl": round(pnl, 2),
                        "pnl_percent": round(pnl_percent, 2),
                    })
                    
                return {
                    "stocks": result,
                    "total_value": round(total_value, 2),
                    "total_pnl": round(total_pnl, 2)
                }
                
    except Exception as e:
        print(f"CRITICAL ERROR Portfolio: {e}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")