# test_tradingview.py
from tradingview_ta import TA_Handler, Interval

def check_symbol_on_tradingview(symbol: str):
    """
    Intenta obtener datos para un símbolo de TradingView para verificar
    la conexión y la existencia del símbolo.
    """
    try:
        print(f"\nIntentando obtener datos para '{symbol}'...")
        
        # Asegurarse de que el símbolo tiene el formato correcto para Binance
        if not symbol.endswith("USDT"):
            symbol += "USDT"
            print(f"Símbolo ajustado a: '{symbol}'")

        handler = TA_Handler(
            symbol=symbol,
            screener="crypto",
            exchange="binance",
            interval=Interval.INTERVAL_15_MINUTES
        )
        
        analysis = handler.get_analysis().summary
        
        print("\n" + "="*40)
        print(f"✅ ¡ÉXITO! Conexión establecida y símbolo '{symbol}' encontrado.")
        print(f"   Recomendación en 15 minutos: {analysis.get('RECOMMENDATION')}")
        print("="*40)

    except Exception as e:
        print("\n" + "!"*40)
        if "Exchange or symbol not found" in str(e):
            print(f"❌ ERROR: El símbolo '{symbol}' no fue encontrado en Binance a través de la API de TradingView.")
        else:
            print(f"❌ ERROR DE CONEXIÓN: No se pudo obtener datos.")
            print(f"   Detalle: {e}")
        print("!"*40)

if __name__ == "__main__":
    print("--- Script de Verificación de Conexión con TradingView ---")
    while True:
        user_input = input("\nIngrese un símbolo para verificar (ej. BTC, ETHUSDT) o escriba 'salir' para terminar: ")
        if user_input.lower() == 'salir':
            break
        if not user_input:
            continue
        
        check_symbol_on_tradingview(user_input.upper())
