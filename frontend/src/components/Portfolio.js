import React from 'react';

function Portfolio({ portfolio }) {
  // Trạng thái loading nếu dữ liệu chưa về
  if (!portfolio) return <p style={{ textAlign: 'center', padding: '20px' }}>Loading portfolio...</p>;

  const stocks = portfolio?.stocks ?? [];

  // Hàm format số tiền cho gọn (ví dụ: 1,234.56)
  const f = (num) => (num !== undefined ? Number(num).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : "0.00");

  return (
    <div style={{ background: "#1a1a1a", color: "#eee", padding: "20px", borderRadius: "12px", maxWidth: "600px", margin: "auto" }}>
      <h2 style={{ borderBottom: "2px solid #333", paddingBottom: "10px", marginTop: 0 }}>📊 My Portfolio</h2>

      {stocks.length === 0 ? (
        <p style={{ color: "#888", fontStyle: "italic" }}>No holdings found.</p>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
          {stocks.map((s) => {
            const isProfit = (s.pnl ?? 0) >= 0;
            return (
              <div key={s.symbol} style={{ background: "#252525", padding: "15px", borderRadius: "8px", borderLeft: `4px solid ${isProfit ? "#26a69a" : "#ef5350"}` }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
                  <b style={{ fontSize: "1.2em", color: "#fff" }}>{s.symbol}</b>
                  <span style={{ fontSize: "0.9em", color: "#aaa" }}>Qty: {s.qty}</span>
                </div>

                <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.95em" }}>
                  <div>
                    <span style={{ color: "#888" }}>Avg:</span> ${f(s.avg_price)} 
                    <br />
                    <span style={{ color: "#888" }}>Current:</span> ${f(s.current_price)}
                  </div>

                  <div style={{ textAlign: "right" }}>
                    <div style={{ fontWeight: "bold", color: isProfit ? "#26a69a" : "#ef5350" }}>
                      {isProfit ? "+" : ""}{f(s.pnl)}
                    </div>
                    <div style={{ fontSize: "0.85em", color: isProfit ? "#26a69a" : "#ef5350" }}>
                      ({isProfit ? "+" : ""}{(s.pnl_percent ?? 0).toFixed(2)}%)
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div style={{ marginTop: "20px", padding: "15px", background: "#222", borderRadius: "8px", border: "1px solid #333" }}>
        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "5px" }}>
          <span style={{ color: "#aaa" }}>Total Value:</span>
          <b style={{ color: "#fff" }}>${f(portfolio.total_value)}</b>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: "1.1em" }}>
          <span style={{ color: "#aaa" }}>Total PnL:</span>
          <b style={{ color: (portfolio.total_pnl ?? 0) >= 0 ? "#26a69a" : "#ef5350" }}>
            {(portfolio.total_pnl ?? 0) >= 0 ? "+" : ""}{f(portfolio.total_pnl)}
          </b>
        </div>
      </div>
    </div>
  );
}

export default Portfolio;