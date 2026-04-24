import { createChart, CandlestickSeries } from "lightweight-charts";
import { useEffect, useRef } from "react";

function CandleChart({ data }) {
  const chartContainerRef = useRef();

  useEffect(() => {
    // SỬA LỖI Ở ĐÂY: Kiểm tra data có thực sự là một mảng hay không
    // Nếu API trả về lỗi (Object) hoặc undefined, code sẽ dừng tại đây thay vì chạy tiếp vào .map()
    if (!data || !Array.isArray(data) || data.length === 0) {
      console.warn("CandleChart: Dữ liệu chưa sẵn sàng hoặc không phải mảng", data);
      return;
    }

    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: 400,
      layout: { backgroundColor: '#ffffff', textColor: '#333' },
      grid: { vertLines: { color: '#f0f0f0' }, horzLines: { color: '#f0f0f0' } },
      timeScale: {
        timeVisible: true, // Hiện giờ phút dưới trục X
        secondsVisible: false,
      },
    });

    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#26a69a', 
      downColor: '#ef5350', 
      borderVisible: false, 
      wickUpColor: '#26a69a', 
      wickDownColor: '#ef5350',
    });

    try {
      const formatted = data.map(d => ({
        // Đổi sang Unix Timestamp giây
        time: Math.floor(new Date(d.date).getTime() / 1000),
        open: parseFloat(d.open),
        high: parseFloat(d.high),
        low: parseFloat(d.low),
        close: parseFloat(d.close)
      })).sort((a, b) => a.time - b.time);

      // Loại bỏ các nến trùng thời gian (tránh lỗi Lightweight Charts)
      const uniqueFormatted = formatted.filter((v, i, a) => 
        a.findIndex(t => t.time === v.time) === i
      );

      candleSeries.setData(uniqueFormatted);
    } catch (error) {
      console.error("Lỗi khi định dạng dữ liệu biểu đồ:", error);
    }

    // Tự động căn chỉnh biểu đồ cho vừa dữ liệu
    chart.timeScale().fitContent();

    // Cleanup: Xóa biểu đồ cũ khi component re-render hoặc unmount
    return () => chart.remove();
  }, [data]);

  return (
    <div 
      ref={chartContainerRef} 
      style={{ position: 'relative', width: '100%', border: '1px solid #ddd' }} 
    />
  );
}

export default CandleChart;