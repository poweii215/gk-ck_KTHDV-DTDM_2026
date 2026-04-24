from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import trading, portfolio, market, ingest, signals, prediction

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(portfolio.router)
app.include_router(market.router)
app.include_router(trading.router)
app.include_router(ingest.router)
app.include_router(signals.router)
app.include_router(prediction.router)