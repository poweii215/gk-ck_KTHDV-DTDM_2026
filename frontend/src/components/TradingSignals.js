import { useEffect, useState, useCallback } from "react";
import { getTradingSignal, getAllSignals, getTopSignals } from "../api";

function TradingSignals({ symbol }) {
  const [signals, setSignals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [viewMode, setViewMode] = useState("single"); // single, top, all

  // 1. Dùng useCallback để hàm loadData không bị tạo lại sau mỗi lần render
  // Điều này giúp fix lỗi "missing dependency" trong useEffect
  const loadData = useCallback(async () => {
    // Nếu ở chế độ xem đơn lẻ mà chưa chọn symbol thì không gọi API
    if (viewMode === "single" && !symbol) return;

    setLoading(true);
    try {
      let data = [];
      if (viewMode === "single") {
        const res = await getTradingSignal(symbol);
        // Kiểm tra nếu res tồn tại và có dữ liệu hợp lệ
        data = (res && res.symbol) ? [res] : [];
      } else if (viewMode === "top") {
        const res = await getTopSignals(10);
        data = res?.signals || [];
      } else {
        const res = await getAllSignals();
        data = res?.signals || [];
      }
      setSignals(data);
    } catch (err) {
      console.error("Lỗi khi tải tín hiệu giao dịch:", err);
      setSignals([]);
    } finally {
      setLoading(false);
    }
  }, [symbol, viewMode]); // Hàm này chỉ tạo lại khi symbol hoặc viewMode thay đổi

  // 2. useEffect gọi loadData một cách an toàn
  useEffect(() => {
    loadData();
  }, [loadData]);

  return (
    <div style={{ 
      background: "#1a1a1a", 
      color: "#eee", 
      padding: "20px", 
      borderRadius: "12px", 
      border: "1px solid #17a2b8",
      minHeight: "150px" 
    }}>
      {/* Header & Tabs */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "20px" }}>
        <h3 style={{ margin: 0, color: "#17a2b8" }}>💡 AI Trading Signals</h3>
        <div style={{ display: "flex", gap: "5px" }}>
          {["single", "top", "all"].map(mode => (
            <button 
              key={mode} 
              onClick={() => setViewMode(mode)} 
              style={{ 
                background: viewMode === mode ? "#17a2b8" : "#333", 
                color: "white", 
                border: "none", 
                padding: "6px 12px", 
                borderRadius: "4px", 
                cursor: "pointer",
                fontSize: "12px",
                fontWeight: "bold",
                transition: "0.3s"
              }}
            >
              {mode.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      {loading ? (
        <p style={{ textAlign: "center", color: "#888" }}>正在计算 (Calculating)...</p>
      ) : signals.length > 0 ? (
        signals.map((sig, index) => (
          <div 
            key={`${sig.symbol}-${index}`} 
            style={{ 
              background: "#252525", 
              padding: "15px", 
              borderRadius: "8px", 
              marginBottom: "10px",
              borderLeft: `4px solid ${sig.signal === "BUY" ? "#26a69a" : sig.signal === "SELL" ? "#ef5350" : "#888"}`
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", fontWeight: "bold" }}>
              <span>{sig.symbol}</span>
              <span style={{ color: sig.signal === "BUY" ? "#26a69a" : sig.signal === "SELL" ? "#ef5350" : "#888" }}>
                {sig.signal || "HOLD"}
              </span>
            </div>
            
            <div style={{ fontSize: "0.8em", color: "#888", marginTop: "8px", display: "flex", justifyContent: "space-between" }}>
              <span>Độ tin cậy (Strength)</span>
              <span>{(Number(sig.strength || 0) * 100).toFixed(0)}%</span>
            </div>

            {/* Strength Bar */}
            <div style={{ width: "100%", height: "6px", background: "#333", marginTop: "6px", borderRadius: "3px", overflow: "hidden" }}>
              <div style={{ 
                width: `${(sig.strength || 0) * 100}%`, 
                height: "100%", 
                background: sig.signal === "BUY" ? "#26a69a" : sig.signal === "SELL" ? "#ef5350" : "#888",
                transition: "width 0.5s ease-in-out"
              }} />
            </div>
          </div>
        ))
      ) : (
        <p style={{ textAlign: "center", color: "#666", padding: "20px" }}>
          {viewMode === "single" ? `Chưa có dữ liệu cho ${symbol}` : "Không tìm thấy tín hiệu nào."}
        </p>
      )}
    </div>
  );
}

export default TradingSignals;