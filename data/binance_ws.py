import websocket
import json
import requests
import threading
import time
from datetime import datetime
from queue import Queue

FASTAPI_URL = "http://127.0.0.1:8000/ingest/binance"
REQUEST_TIMEOUT = 60
MAX_RETRIES = 3
BATCH_SIZE = 3
FLUSH_INTERVAL = 60

symbols = [
    "btcusdt", "ethusdt", "bnbusdt", "solusdt", "xrpusdt",
    "adausdt", "dogeusdt", "ltcusdt", "dotusdt"
]

streams = "/".join([f"{s}@kline_1h" for s in symbols])
socket_url = f"wss://stream.binance.com:9443/stream?streams={streams}"

session = requests.Session()
BUFFER = []
lock = threading.Lock()

SEND_QUEUE = Queue()

def sender_worker():
    while True:
        batch = SEND_QUEUE.get()

        for attempt in range(MAX_RETRIES):
            try:
                response = session.post(
                    FASTAPI_URL,
                    json=batch,
                    timeout=REQUEST_TIMEOUT
                )

                if response.status_code in [200, 201, 202]:
                    print(f"Sent batch: {len(batch)} candles")
                    break
                else:
                    print(f"Server error {response.status_code}: {response.text}")

            except Exception as e:
                print(f"Attempt {attempt+1} failed: {e}")
                time.sleep(2)

        SEND_QUEUE.task_done()


def send_batch():
    global BUFFER

    with lock:
        if not BUFFER:
            return
        current_batch = list(BUFFER)
        BUFFER = []

    SEND_QUEUE.put(current_batch)

def on_message(ws, message):
    global BUFFER

    try:
        data = json.loads(message)
        k = data["data"]["k"]

        # chỉ lấy candle đã đóng
        if not k["x"]:
            return

        candle = {
            "symbol": k["s"].upper(),
            "open": float(k["o"]),
            "high": float(k["h"]),
            "low": float(k["l"]),
            "close": float(k["c"]),
            "volume": float(k["v"]),
            "timestamp": int(k["t"])
        }

        with lock:
            BUFFER.append(candle)
            size = len(BUFFER)

        print(f"🕒 {candle['symbol']} CLOSED | {candle['close']} | Buf: {size}")

        if size >= BATCH_SIZE:
            send_batch()

    except Exception as e:
        print(f"Parse error: {e}")


def flush_loop():
    while True:
        time.sleep(FLUSH_INTERVAL)

        with lock:
            has_data = len(BUFFER) > 0

        if has_data:
            print("Periodic flush...")
            send_batch()


def on_open(ws):
    print("Connected to Binance WebSocket (1H)")


def on_error(ws, error):
    print(f"WebSocket Error: {error}")


def on_close(ws, close_status_code, close_msg):
    print(f"WebSocket Closed: {close_msg}")


# ================= MAIN =================
def run_ws():
    ws = websocket.WebSocketApp(
        socket_url,
        on_message=on_message,
        on_open=on_open,
        on_error=on_error,
        on_close=on_close
    )

    ws.run_forever(ping_interval=20, ping_timeout=10)


if __name__ == "__main__":
    print(f"Starting 1H Stream for {len(symbols)} symbols...")

    threading.Thread(target=sender_worker, daemon=True).start()
    threading.Thread(target=flush_loop, daemon=True).start()
    while True:
        try:
            run_ws()
        except Exception as e:
            print(f"Reconnecting after error: {e}")
            time.sleep(5)