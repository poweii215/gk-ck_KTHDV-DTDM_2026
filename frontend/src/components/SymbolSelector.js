import { useEffect, useState } from "react";
import { getSymbols } from "../api";

function SymbolSelector({ onSelect }) {
  const [symbols, setSymbols] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    getSymbols()
      .then(res => {
        // Đảm bảo lấy đúng mảng symbols từ response
        setSymbols(res.symbols || []);
      })
      .catch(err => console.error("Lỗi tải danh sách mã:", err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div style={{ marginBottom: "20px" }}>
      <label htmlFor="symbol-select" style={{ marginRight: "10px", fontWeight: "bold", color: "#ccc" }}>
        🚀 Chọn đồng coin:
      </label>
      <select 
        id="symbol-select"
        onChange={(e) => onSelect(e.target.value)}
        disabled={loading || symbols.length === 0}
        style={{
          padding: "8px 12px",
          borderRadius: "6px",
          background: "#252525",
          color: "#fff",
          border: "1px solid #444",
          cursor: "pointer",
          outline: "none"
        }}
      >
        {loading ? (
          <option>Đang tải...</option>
        ) : (
          <>
            <option value="">-- Chọn mã --</option>
            {symbols.map(s => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </>
        )}
      </select>
      
      {symbols.length === 0 && !loading && (
        <span style={{ marginLeft: "10px", color: "#ef5350", fontSize: "0.8em" }}>
          Không tìm thấy mã nào!
        </span>
      )}
    </div>
  );
}

export default SymbolSelector;