from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import time
from core.db import get_conn

router = APIRouter(prefix="/trade", tags=["Trading"])

class Order(BaseModel):
    symbol: str
    qty: int

# Cache đơn giản
price_cache = {}
price_time = {}
CACHE_TTL = 10


def get_price(cursor, symbol):
    now = time.time()
    if symbol in price_cache and now - price_time[symbol] < CACHE_TTL:
        return price_cache[symbol]

    cursor.execute("""
        SELECT close FROM `main`.`default`.`silver_stock_prices`
        WHERE symbol = ? ORDER BY date DESC LIMIT 1
    """, (symbol,))
    
    row = cursor.fetchone()
    if not row: return None
    
    price = float(row[0])
    price_cache[symbol] = price
    price_time[symbol] = now
    return price

@router.post("/buy")
def buy(order: Order):
    try:
        # MỞ KẾT NỐI MỚI CHO MỖI REQUEST
        with get_conn() as conn:
            with conn.cursor() as cursor:
                # 1. Ép sử dụng đúng Catalog và Schema
                cursor.execute("USE CATALOG main")
                cursor.execute("USE SCHEMA default")

                price = get_price(cursor, order.symbol)
                if not price:
                    raise HTTPException(status_code=404, detail=f"No price found for {order.symbol}")

                # 2. Ghi đè đường dẫn bảng bằng backticks để tránh lỗi NOT_FOUND
                cursor.execute("""
                    INSERT INTO `main`.`default`.`orders`
                    VALUES ('BUY', ?, ?, ?, current_timestamp())
                """, (order.symbol, price, order.qty))

                # 3. Xử lý Portfolio
                cursor.execute("SELECT qty, avg_price FROM `main`.`default`.`portfolio` WHERE symbol = ?", (order.symbol,))
                row = cursor.fetchone()

                if row:
                    old_qty, old_avg = row
                    new_qty = old_qty + order.qty
                    new_avg = ((old_qty * old_avg) + (order.qty * price)) / new_qty

                    cursor.execute("""
                        UPDATE `main`.`default`.`portfolio`
                        SET qty = ?, avg_price = ?
                        WHERE symbol = ?
                    """, (new_qty, new_avg, order.symbol))
                else:
                    cursor.execute("""
                        INSERT INTO `main`.`default`.`portfolio`
                        VALUES (?, ?, ?)
                    """, (order.symbol, order.qty, price))

                # Databricks Connector thường tự commit, nhưng lệnh này đảm bảo an toàn
                # conn.commit() 
                
                return {"status": "BUY OK", "symbol": order.symbol, "price": price, "qty": order.qty}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sell")
def sell(order: Order):
    try:
        with get_conn() as conn:
            with conn.cursor() as cursor:
                cursor.execute("USE CATALOG main")
                cursor.execute("USE SCHEMA default")

                price = get_price(cursor, order.symbol)
                if not price:
                    raise HTTPException(status_code=404, detail="No price found")

                cursor.execute("SELECT qty FROM `main`.`default`.`portfolio` WHERE symbol = ?", (order.symbol,))
                row = cursor.fetchone()

                if not row or row[0] < order.qty:
                    raise HTTPException(status_code=400, detail="Not enough quantity in portfolio")

                qty = row[0]

                # Ghi lệnh SELL
                cursor.execute("""
                    INSERT INTO `main`.`default`.`orders`
                    VALUES ('SELL', ?, ?, ?, current_timestamp())
                """, (order.symbol, price, order.qty))

                new_qty = qty - order.qty
                if new_qty == 0:
                    cursor.execute("DELETE FROM `main`.`default`.`portfolio` WHERE symbol = ?", (order.symbol,))
                else:
                    cursor.execute("UPDATE `main`.`default`.`portfolio` SET qty = ? WHERE symbol = ?", (new_qty, order.symbol))

                return {"status": "SELL OK", "price": price}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))