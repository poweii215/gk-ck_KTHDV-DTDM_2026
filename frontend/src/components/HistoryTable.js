import { useEffect, useState } from "react";
import axios from "axios";

function HistoryTable({ symbol }) {
  const [data, setData] = useState([]);

  useEffect(() => {
    // Gọi API lấy lịch sử từ Databricks thông qua Backend
    axios.get(`http://localhost:8000/market/history?symbol=${symbol}`)
      .then(res => {
        const result = res.data;
        const arr = Array.isArray(result) ? result : (result.data || []);

        // Sắp xếp từ mới nhất xuống cũ nhất để hiển thị bảng
        const sorted = [...arr].sort(
          (a, b) => new Date(b.date) - new Date(a.date)
        );

        setData(sorted.slice(0, 50)); // Hiển thị 50 bản ghi gần nhất
      })
      .catch(err => console.error("Lỗi lấy dữ liệu:", err));
  }, [symbol]);

  const formatNumber = (num) => num ? Number(num).toLocaleString(undefined, { minimumFractionDigits: 2 }) : "-";
  
  const formatDate = (dateStr) => {
    const d = new Date(dateStr);
    return d.toLocaleString('vi-VN', { hour: '2-digit', minute: '2-digit', day: '2-digit', month: '2-digit' });
  };

  return (
    <div style={{ background: "#1a1a1a", color: "#eee", padding: "15px", borderRadius: "8px" }}>
      <h3 style={{ borderBottom: "1px solid #333", paddingBottom: "10px" }}>
        📊 {symbol} History (Latest Candles)
      </h3>

      <div style={{ maxHeight: "500px", overflowY: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", textAlign: "right" }}>
          <thead style={{ position: "sticky", top: 0, background: "#222", fontSize: "14px" }}>
            <tr>
              <th style={{ textAlign: "left", padding: "10px" }}>Time</th>
              <th>Open</th>
              <th>High</th>
              <th>Low</th>
              <th>Close</th>
              <th style={{ paddingRight: "10px" }}>Volume</th>
            </tr>
          </thead>
          <tbody style={{ fontSize: "13px" }}>
            {data.map((d, i) => {
              const isUp = d.close >= d.open;
              return (
                <tr key={i} style={{ borderBottom: "1px solid #222" }}>
                  <td style={{ textAlign: "left", padding: "8px", color: "#aaa" }}>{formatDate(d.date)}</td>
                  <td>{formatNumber(d.open)}</td>
                  <td style={{ color: "#26a69a" }}>{formatNumber(d.high)}</td>
                  <td style={{ color: "#ef5350" }}>{formatNumber(d.low)}</td>
                  <td style={{ color: isUp ? "#26a69a" : "#ef5350", fontWeight: "bold" }}>
                    {formatNumber(d.close)}
                  </td>
                  <td style={{ paddingRight: "10px", color: "#888" }}>{formatNumber(d.volume)}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default HistoryTable;