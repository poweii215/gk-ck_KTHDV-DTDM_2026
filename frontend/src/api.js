const API = "http://localhost:8000";

// --- Giao dịch ---
export const buy = (symbol, qty) =>
  fetch(`${API}/trade/buy`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symbol, qty }),
  }).then((res) => res.json());

export const sell = (symbol, qty) =>
  fetch(`${API}/trade/sell`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symbol, qty }),
  }).then((res) => res.json());

// --- Dữ liệu tài khoản & Thị trường ---
export const getPortfolio = () => fetch(`${API}/portfolio`).then((res) => res.json());
export const getSymbols = () => fetch(`${API}/market/symbols`).then((res) => res.json());
export const getHistory = (symbol) => fetch(`${API}/market/history?symbol=${symbol}`).then((res) => res.json());

// --- Tín hiệu AI ---
export const getTradingSignal = (symbol) => fetch(`${API}/api/signals/${symbol}`).then((res) => res.json());
export const getAllSignals = () => fetch(`${API}/api/signals`).then((res) => res.json());
export const getTopSignals = (count = 10) => fetch(`${API}/api/signals/top/${count}`).then((res) => res.json());

// --- Dự báo giá (XGBoost Multi-step) ---
export const getPriceForecast = (symbol) => 
  fetch(`${API}/api/predict/${symbol}`).then((res) => res.json());