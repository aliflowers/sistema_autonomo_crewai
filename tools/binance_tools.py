# tools/binance_tools.py
import os
import pandas as pd
import json
from crewai_tools import BaseTool, tool
from binance.client import Client
try:
    import talib
except ImportError:
    talib = None

class BinanceClient:
    _client = None
    @classmethod
    def get_client(cls):
        if cls._client is None:
            api_key = os.getenv("BINANCE_FUTURES_TESTNET_API_KEY")
            api_secret = os.getenv("BINANCE_FUTURES_TESTNET_API_SECRET")
            if api_key and "tu_clave" not in api_key:
                cls._client = Client(api_key, api_secret, testnet=True)
                cls._client.FUTURES_URL = 'https://testnet.binancefuture.com/fapi'
        return cls._client

@tool("Escaner de Oportunidades de Mercado")
def scan_market_tool() -> str:
    """Escanea Binance Futures para encontrar los 10 pares USDT más volátiles que tengan un estatus 'TRADING'."""
    client = BinanceClient.get_client()
    if not client: return "Error: Cliente de Binance no configurado."
    try:
        exchange_info = client.futures_exchange_info()
        trading_symbols = {s['symbol'] for s in exchange_info['symbols'] if s['status'] == 'TRADING'}
        tickers = client.futures_ticker()
        usdt_pairs = [t for t in tickers if t['symbol'].endswith('USDT') and not t['symbol'].startswith('DEFI') and t['symbol'] in trading_symbols]
        top_volume = sorted(usdt_pairs, key=lambda x: float(x['quoteVolume']), reverse=True)
        top_volatility = sorted(top_volume[:50], key=lambda x: abs(float(x['priceChangePercent'])), reverse=True)
        return ", ".join([p['symbol'] for p in top_volatility[:10]])
    except Exception as e: return f"Error durante el escaneo: {e}"

def _calculate_pivot_points(df: pd.DataFrame):
    prev_day = df.iloc[-2]
    high, low, close = prev_day['high'], prev_day['low'], prev_day['close']
    pivot = (high + low + close) / 3
    s1, r1 = (pivot * 2) - high, (pivot * 2) - low
    s2, r2 = pivot - (high - low), pivot + (high - low)
    return {"pivot": f"{pivot:.4f}", "s1": f"{s1:.4f}", "r1": f"{r1:.4f}", "s2": f"{s2:.4f}", "r2": f"{r2:.4f}"}

class MarketAnalysisTool(BaseTool):
    name: str = "Analizador Técnico Detallado"
    description: str = "Proporciona datos técnicos detallados (Precio, RSI, ATR, Puntos Pivote Diarios) para un símbolo."
    def _run(self, symbol_string: str) -> str:
        client = BinanceClient.get_client()
        if not client: return "Error: Cliente no configurado."
        if not talib: return json.dumps({"error": "TA-Lib no instalado."})
        symbol = symbol_string.strip()
        try:
            klines_15m = client.futures_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_15MINUTE, limit=200)
            df_15m = pd.DataFrame(klines_15m, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'ct', 'qav', 'not', 'tbav', 'tbqav', 'ig'])
            df_15m[['open', 'high', 'low', 'close']] = df_15m[['open', 'high', 'low', 'close']].apply(pd.to_numeric)
            klines_1d = client.futures_klines(symbol=symbol, interval=Client.KLINE_INTERVAL_1DAY, limit=2)
            df_1d = pd.DataFrame(klines_1d, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'ct', 'qav', 'not', 'tbav', 'tbqav', 'ig'])
            df_1d[['open', 'high', 'low', 'close']] = df_1d[['open', 'high', 'low', 'close']].apply(pd.to_numeric)
            if len(df_15m) < 15 or len(df_1d) < 2: return json.dumps({"error": f"No hay suficientes datos para {symbol}."})
            
            rsi = talib.RSI(df_15m['close'], timeperiod=14).iloc[-1]
            atr = talib.ATR(df_15m['high'], df_15m['low'], df_15m['close'], timeperiod=14).iloc[-1]
            current_price = df_15m['close'].iloc[-1]
            pivots = _calculate_pivot_points(df_1d)

            if atr == 0.0:
                return json.dumps({
                    "symbol": symbol,
                    "error": "Datos no fiables. El ATR calculado es cero, lo que indica falta de volatilidad o datos insuficientes."
                })

            return json.dumps({"symbol": symbol, "current_price": f"{current_price:.4f}", "rsi_15m": f"{rsi:.2f}", "atr_15m": f"{atr:.4f}", "pivots": pivots})
        except Exception as e: return json.dumps({"error": f"Error analizando {symbol}: {e}"})

class CalculateTradeParametersTool(BaseTool):
    name: str = "Motor de Cálculo de Riesgo Determinista"
    description: str = "Calcula los parámetros de una operación. Acepta UNA SOLA CADENA con 6 args separados por comas: symbol,ai_confidence,ai_bias,current_price,atr,suggested_rr_ratio"
    def _run(self, trade_data_string: str) -> str:
        try:
            if (trade_data_string.startswith("'") and trade_data_string.endswith("'")) or \
               (trade_data_string.startswith('"') and trade_data_string.endswith('"')):
                trade_data_string = trade_data_string[1:-1]
            parts = trade_data_string.split(',')
            if len(parts) != 6: return f"RECHAZADO: Formato incorrecto. Se esperaban 6 argumentos. Recibido: {trade_data_string}"
            symbol, ai_confidence, ai_bias, current_price, atr, suggested_rr_ratio = parts[0].strip(), float(parts[1]), parts[2].strip().upper(), float(parts[3]), float(parts[4]), float(parts[5])
            MIN_CONFIDENCE = 6.0
            if ai_confidence < MIN_CONFIDENCE: return f"RECHAZADO: Confianza ({ai_confidence}) por debajo del mínimo ({MIN_CONFIDENCE})."
            MIN_RR_RATIO, MAX_RR_RATIO = 1.5, 3.0
            risk_reward_ratio = max(MIN_RR_RATIO, min(MAX_RR_RATIO, suggested_rr_ratio))
            stop_loss_distance = atr * 2
            if stop_loss_distance == 0: return "RECHAZADO: ATR es cero."
            take_profit_distance = stop_loss_distance * risk_reward_ratio
            if ai_bias == 'BUY':
                stop_loss_price = current_price - stop_loss_distance
                take_profit_price = current_price + take_profit_distance
            else:
                stop_loss_price = current_price + stop_loss_distance
                take_profit_price = current_price - take_profit_distance
            TOTAL_CAPITAL, RISK_PER_TRADE_PERCENT = 10000.0, 0.02
            risk_amount_usd = TOTAL_CAPITAL * RISK_PER_TRADE_PERCENT
            quantity = risk_amount_usd / stop_loss_distance
            return json.dumps({"status": "APROBADO", "symbol": symbol, "side": ai_bias.lower(), "quantity": round(quantity, 3), "stop_loss_price": round(stop_loss_price, 4), "take_profit_price": round(take_profit_price, 4)})
        except Exception as e: return f"Error en cálculo: {e}. Entrada: '{trade_data_string}'"

class ExecuteTradeTool(BaseTool):
    name: str = "Ejecutor de Órdenes de Trading"
    description: str = "Ejecuta la orden de entrada con SL/TP. Acepta UNA SOLA CADENA con 5 args separados por comas: symbol,side,quantity,stop_loss_price,take_profit_price"
    def _run(self, order_data_string: str) -> str:
        client = BinanceClient.get_client()
        if not client: return "Error: Cliente no configurado."
        try:
            parts = order_data_string.split(',')
            if len(parts) != 5: return f"Error de ejecución: Formato incorrecto. Se esperaban 5 argumentos. Recibido: {order_data_string}"
            symbol, side, quantity, stop_loss_price, take_profit_price = parts[0].strip(), parts[1].strip().upper(), float(parts[2]), float(parts[3]), float(parts[4])
            opposite_side = 'SELL' if side == 'BUY' else 'BUY'
            print(f"--- SIMULANDO EJECUCIÓN DE TRADE 'TODO EN UNO' ---")
            print(f"Símbolo: {symbol}, Lado: {side}, Cantidad: {quantity}")
            print(f"Stop Loss: {stop_loss_price}, Take Profit: {take_profit_price}")
            print(f"--- FIN DE LA SIMULACIÓN ---")
            return f"ÉXITO: Lote de órdenes para {symbol} procesado en MODO SIMULACIÓN."
        except Exception as e: return f"Error de ejecución: {e}."

class NoOpTool(BaseTool):
    name: str = "Finalizar sin Operar"
    description: str = "Usa esta herramienta cuando decidas no operar. Proporciona una razón clara."
    def _run(self, reason: str) -> str:
        return f"Decisión de no operar tomada. Razón: {reason}"

market_analysis_tool = MarketAnalysisTool()
calculate_trade_tool = CalculateTradeParametersTool()
execute_trade_tool = ExecuteTradeTool()
no_op_tool = NoOpTool()
