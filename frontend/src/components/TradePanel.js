import { useState } from "react";

function TradePanel({ symbol, onBuy, onSell }) {
  const [qty, setQty] = useState(1);
  const [error, setError] = useState("");

  const validateAndExecute = (action) => {
    if (!qty || qty <= 0) {
      setError("Số lượng phải lớn hơn 0");
      return;
    }
    setError(""); // Xóa lỗi nếu hợp lệ
    action(qty);
  };

  return (
    <div style={{
      background: "#1a1a1a",
      padding: "20px",
      borderRadius: "12px",
      border: "1px solid #333",
      color: "#eee",
      maxWidth: "300px"
    }}>
      <h3 style={{ marginTop: 0, color: "#aaa", fontSize: "0.9em", textTransform: "uppercase" }}>
        Giao dịch {symbol || "---"}
      </h3>

      <div style={{ marginBottom: "15px" }}>
        <label style={{ display: "block", marginBottom: "8px", fontSize: "0.85em" }}>Số lượng:</label>
        <input
          type="number"
          value={qty}
          min="1"
          onChange={(e) => {
            const val = Number(e.target.value);
            setQty(val);
            if (val > 0) setError("");
          }}
          style={{
            width: "100%",
            padding: "10px",
            background: "#252525",
            border: "1px solid #444",
            borderRadius: "6px",
            color: "#fff",
            fontSize: "1.1em",
            boxSizing: "border-box"
          }}
        />
        {error && <p style={{ color: "#ef5350", fontSize: "0.8em", marginTop: "5px" }}>{error}</p>}
      </div>

      <div style={{ display: "flex", gap: "10px" }}>
        <button
          onClick={() => validateAndExecute(onBuy)}
          style={{
            flex: 1,
            padding: "12px",
            background: "#26a69a",
            color: "white",
            border: "none",
            borderRadius: "6px",
            fontWeight: "bold",
            cursor: "pointer",
            transition: "opacity 0.2s"
          }}
          onMouseOver={(e) => e.target.style.opacity = "0.8"}
          onMouseOut={(e) => e.target.style.opacity = "1"}
        >
          BUY
        </button>

        <button
          onClick={() => validateAndExecute(onSell)}
          style={{
            flex: 1,
            padding: "12px",
            background: "#ef5350",
            color: "white",
            border: "none",
            borderRadius: "6px",
            fontWeight: "bold",
            cursor: "pointer",
            transition: "opacity 0.2s"
          }}
          onMouseOver={(e) => e.target.style.opacity = "0.8"}
          onMouseOut={(e) => e.target.style.opacity = "1"}
        >
          SELL
        </button>
      </div>

      <div style={{ marginTop: "15px", display: "flex", justifyContent: "space-around" }}>
         {[10, 50, 100].map(val => (
           <button 
             key={val}
             onClick={() => setQty(val)}
             style={{ 
               background: "transparent", 
               border: "1px solid #444", 
               color: "#888", 
               fontSize: "0.75em",
               padding: "2px 8px",
               borderRadius: "4px",
               cursor: "pointer"
             }}
           >
             +{val}
           </button>
         ))}
      </div>
    </div>
  );
}

export default TradePanel;