# tools/tradingview_tools.py
from crewai_tools import BaseTool
from tradingview_ta import TA_Handler, Interval

class TradingViewTool(BaseTool):
    name: str = "Análisis Técnico de TradingView"
    description: str = "Obtiene una recomendación de análisis técnico ('BUY', 'SELL', 'NEUTRAL') de TradingView para un símbolo. Acepta un único argumento: el símbolo como cadena de texto."

    def _run(self, symbol_string: str) -> str:
        symbol = symbol_string.strip()
        try:
            if not symbol.endswith("USDT"):
                symbol += "USDT"

            handler_15m = TA_Handler(symbol=symbol, screener="crypto", exchange="binance", interval=Interval.INTERVAL_15_MINUTES)
            analysis_15m = handler_15m.get_analysis().summary
            
            handler_1h = TA_Handler(symbol=symbol, screener="crypto", exchange="binance", interval=Interval.INTERVAL_1_HOUR)
            analysis_1h = handler_1h.get_analysis().summary
            
            return f"Análisis de TradingView para {symbol}:\n- 15 Minutos: {analysis_15m['RECOMMENDATION']}\n- 1 Hora: {analysis_1h['RECOMMENDATION']}"
        except Exception as e:
            return f"Error obteniendo datos de TradingView para {symbol}: {e}"

tradingview_tool = TradingViewTool()
