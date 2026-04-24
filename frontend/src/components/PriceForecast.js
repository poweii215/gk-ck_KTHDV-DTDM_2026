import React, { useState, useEffect } from 'react';
import { getPriceForecast } from '../api';

const PriceForecast = ({ symbol }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!symbol) return;
    setLoading(true);
    getPriceForecast(symbol)
      .then(res => {
        setData(res);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [symbol]);

  if (loading) return <p style={{ color: "#888", fontSize: "0.85em", padding: "10px" }}>Đang tính toán dự báo...</p>;
  if (!data || data.status === "INSUFFICIENT_DATA" || !data.forecast) return null;

  return (
    <div style={{ background: "#1a1a1a", borderRadius: "12px", padding: "15px", marginBottom: "20px", border: "1px solid #333" }}>
      <h3 style={{ margin: "0 0 12px 0", fontSize: "0.85em", color: "#f0b90b" }}>🚀 DỰ BÁO GIÁ (5 GIỜ TỚI)</h3>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: "10px" }}>
        {data.forecast.map((item, index) => {
          const isUp = item.predicted_price > data.current_price;
          return (
            <div key={index} style={{ background: "#252525", padding: "8px", borderRadius: "8px", textAlign: "center", border: "1px solid #444" }}>
              <div style={{ fontSize: "0.65em", color: "#888" }}>{item.time}</div>
              <div style={{ fontSize: "0.75em", fontWeight: "bold", color: "#00ffcc", margin: "4px 0" }}>{item.step}</div>
              <div style={{ fontSize: "0.85em", fontFamily: "monospace" }}>${item.predicted_price.toLocaleString()}</div>
              <div style={{ fontSize: "0.7em", color: isUp ? "#4caf50" : "#f44336", marginTop: "4px" }}>
                {isUp ? "▲" : "▼"} {Math.abs(((item.predicted_price - data.current_price)/data.current_price)*100).toFixed(2)}%
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default PriceForecast;