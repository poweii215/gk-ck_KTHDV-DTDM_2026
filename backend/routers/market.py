from fastapi import APIRouter, HTTPException
from core.db import get_conn

router = APIRouter(prefix="/market", tags=["Market"])

@router.get("/history")
def history(symbol: str):
    try:
        # Sử dụng 'with get_conn()' để đảm bảo đóng kết nối sau khi dùng
        with get_conn() as conn:
            with conn.cursor() as cursor:
                # LƯU Ý: Kiểm tra lại tên bảng là 'stock_prices' hay 'silver_stock_prices'
                # Tôi sẽ sử dụng 'silver_stock_prices' theo logic Databricks thông thường
                cursor.execute("""
                    SELECT date, open, high, low, close
                    FROM main.default.silver_stock_prices
                    WHERE symbol = ?
                    ORDER BY date ASC
                """, (symbol,))

                rows = cursor.fetchall()

                if not rows:
                    return {"symbol": symbol, "data": [], "message": "No data found"}

                return {
                    "symbol": symbol,
                    "data": [
                        {
                            "date": str(r[0]), # Chuyển date sang string để tránh lỗi JSON
                            "open": float(r[1]) if r[1] is not None else 0,
                            "high": float(r[2]) if r[2] is not None else 0,
                            "low": float(r[3]) if r[3] is not None else 0,
                            "close": float(r[4]) if r[4] is not None else 0
                        }
                        for r in rows
                    ]
                }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.get("/symbols")
def get_symbols():
    try:
        with get_conn() as conn:
            with conn.cursor() as cursor:
                # Đảm bảo bảng main.default.silver_stock_prices đã tồn tại trên Databricks
                query = "SELECT DISTINCT symbol FROM main.default.silver_stock_prices ORDER BY symbol ASC"
                cursor.execute(query)
                rows = cursor.fetchall()
                
                symbols = [row[0] for row in rows]
                return {"symbols": symbols}
    except Exception as e:
        # Chi tiết lỗi trả về sẽ giúp bạn biết bảng nào đang thiếu
        raise HTTPException(status_code=500, detail=f"Error fetching symbols: {str(e)}")