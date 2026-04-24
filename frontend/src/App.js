import { useEffect, useState, useCallback } from "react";
import { getHistory, getPortfolio, buy, sell } from "./api";
import CandleChart from "./components/CandleChart";
import Portfolio from "./components/Portfolio";
import TradePanel from "./components/TradePanel";
import SymbolSelector from "./components/SymbolSelector";
import HistoryTable from "./components/HistoryTable";
import TradingSignals from "./components/TradingSignals";
import PriceForecast from "./components/PriceForecast";

function App() {
  const [symbol, setSymbol] = useState("BTCUSDT");
  const [data, setData] = useState([]);
  const [portfolio, setPortfolio] = useState({ stocks: [], total_value: 0, total_pnl: 0 });
  const [loading, setLoading] = useState(false);

  const fetchData = useCallback(async (currentSymbol) => {
    setLoading(true);
    try {
      const [history, portfolioData] = await Promise.all([getHistory(currentSymbol), getPortfolio()]);
      setData(history || []);
      setPortfolio(portfolioData || { stocks: [] });
    } catch (err) { console.error(err); } finally { setLoading(false); }
  }, []);

  useEffect(() => { fetchData(symbol); }, [symbol, fetchData]);

  const handleTrade = async (action, qty) => {
    try {
      const response = action === "buy" ? await buy(symbol, qty) : await sell(symbol, qty);
      alert(response.message);
      fetchData(symbol);
    } catch (err) { alert("Thao tác thất bại."); }
  };

  return (
    <div style={{ backgroundColor: "#0c0c0c", color: "#ffffff", minHeight: "100vh", padding: "20px" }}>
      <header style={{ display: "flex", justifyContent: "space-between", borderBottom: "1px solid #333", paddingBottom: "15px", marginBottom: "20px" }}>
        <h1 style={{ color: "#f0b90b", margin: 0 }}>🚀 Trading Dashboard</h1>
        <SymbolSelector onSelect={setSymbol} />
      </header>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 380px", gap: "20px" }}>
        <section>
          <div style={{ background: "#1a1a1a", borderRadius: "12px", padding: "15px", marginBottom: "20px" }}>
            {loading ? <p>Loading...</p> : <CandleChart data={data} />}
          </div>
          <PriceForecast symbol={symbol} />
          <TradingSignals symbol={symbol} />
          <div style={{ marginTop: "20px" }}>
            <HistoryTable symbol={symbol} />
          </div>
        </section>

        <aside style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
          <TradePanel symbol={symbol} onBuy={(qty) => handleTrade("buy", qty)} onSell={(qty) => handleTrade("sell", qty)} />
          <Portfolio portfolio={portfolio} />
          <div style={{ background: "#1a1a1a", padding: "15px", borderRadius: "12px", fontSize: "0.85em", color: "#888", border: "1px solid #333" }}>
            <p>● Hệ thống: Online | Backend: FastAPI + Databricks</p>
          </div>
        </aside>
      </div>
    </div>
  );
}

export default App;