from fastapi import APIRouter, HTTPException
import requests
import pandas as pd
import os
from datetime import datetime, timedelta
from core.db import get_conn 

router = APIRouter(prefix="/predict", tags=["Prediction"])

# Lấy host và đảm bảo có https://
HOST = os.getenv("DATABRICKS_HOST", "")
DATABRICKS_URL = HOST if HOST.startswith("https://") else f"https://{HOST}"

TOKEN = os.getenv("DATABRICKS_TOKEN") 
# QUAN TRỌNG: Phải khớp 100% với tên trên giao diện Databricks Serving
ENDPOINT_NAME = "stock_prediction_serving" 

@router.get("/{symbol}")
async def get_future_forecast(symbol: str):
    try:
        with get_conn() as conn:
            # Ép dùng đúng Catalog/Schema
            with conn.cursor() as cursor:
                cursor.execute("USE CATALOG main")
                cursor.execute("USE SCHEMA default")
                
                query = f"SELECT * FROM stock_features WHERE symbol = '{symbol}' ORDER BY date DESC LIMIT 1"
                cursor.execute(query)
                row = cursor.fetchone()
                
                if not row:
                    return {"symbol": symbol, "forecast": [], "status": "INSUFFICIENT_DATA"}
                
                columns = [desc[0] for desc in cursor.description]
                df = pd.DataFrame([row], columns=columns)

        # Tiền xử lý features
        exclude_cols = ['symbol', 'date'] + [c for c in df.columns if 'target' in c]
        features_df = df.drop(columns=exclude_cols)
        features_list = features_df.values.tolist()

        # Gọi Model Serving Endpoint
        url = f"{DATABRICKS_URL}/serving-endpoints/{ENDPOINT_NAME}/invocations"
        headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
        payload = {"dataframe_records": features_list}

        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code != 200:
            # In ra lỗi chi tiết từ Databricks để debug
            error_detail = response.text
            print(f"Databricks Error: {error_detail}")
            raise HTTPException(status_code=response.status_code, detail=f"Model Serving Error: {error_detail}")
            
        res_json = response.json()
        predictions = res_json.get("predictions", [])
        
        if not predictions:
            return {"symbol": symbol, "forecast": [], "status": "NO_PREDICTIONS"}

        if isinstance(predictions[0], list):
            predictions = predictions[0]

        forecast = []
        last_time = pd.to_datetime(df['date'].iloc[0])
        
        for i, price in enumerate(predictions):
            forecast.append({
                "time": (last_time + timedelta(hours=i+1)).strftime("%H:00 %d-%m"),
                "predicted_price": round(float(price), 3),
                "step": f"+{i+1}h"
            })

        return {
            "symbol": symbol, 
            "current_price": float(df['close'].iloc[0]), 
            "forecast": forecast, 
            "status": "SUCCESS"
        }
        
    except Exception as e:
        print(f"Prediction Error Trace: {e}")
        raise HTTPException(status_code=500, detail=str(e))