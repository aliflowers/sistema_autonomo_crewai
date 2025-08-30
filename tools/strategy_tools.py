# tools/strategy_tools.py
import pandas as pd
from binance.client import Client
from tools.binance_tools import BinanceClient
try:
    import talib
except ImportError:
    talib = None

def _get_klines(symbol: str, interval=Client.KLINE_INTERVAL_15MINUTE, limit=200) -> pd.DataFrame:
    """Helper function to get kline data and convert to a pandas DataFrame."""
    client = BinanceClient.get_client()
    if not client:
        return pd.DataFrame()
    
    klines = client.futures_klines(symbol=symbol, interval=interval, limit=limit)
    df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'ct', 'qav', 'not', 'tbav', 'tbqav', 'ig'])
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].apply(pd.to_numeric)
    return df

def check_rsi_extreme(symbol: str) -> str:
    """
    Checks if the RSI is in an extreme zone (oversold or overbought).
    Returns 'BUY' for oversold, 'SELL' for overbought, or 'NEUTRAL'.
    """
    if not talib: return "NEUTRAL"
    df = _get_klines(symbol)
    if len(df) < 14: return "NEUTRAL"
    
    rsi = talib.RSI(df['close'], timeperiod=14).iloc[-1]
    if rsi < 30:
        return "BUY"
    if rsi > 70:
        return "SELL"
    return "NEUTRAL"

def check_ema_crossover(symbol: str) -> str:
    """
    Checks for a crossover between a fast and slow Exponential Moving Average.
    Returns 'BUY' for a bullish crossover, 'SELL' for a bearish crossover, or 'NEUTRAL'.
    """
    if not talib: return "NEUTRAL"
    df = _get_klines(symbol)
    if len(df) < 21: return "NEUTRAL"

    ema_fast = talib.EMA(df['close'], timeperiod=9)
    ema_slow = talib.EMA(df['close'], timeperiod=21)

    # Bullish crossover: fast EMA crosses above slow EMA
    if ema_fast.iloc[-2] < ema_slow.iloc[-2] and ema_fast.iloc[-1] > ema_slow.iloc[-1]:
        return "BUY"
    # Bearish crossover: fast EMA crosses below slow EMA
    if ema_fast.iloc[-2] > ema_slow.iloc[-2] and ema_fast.iloc[-1] < ema_slow.iloc[-1]:
        return "SELL"
    return "NEUTRAL"

def check_bollinger_squeeze(symbol: str) -> bool:
    """
    Checks if the Bollinger Bands are in a 'squeeze', indicating low volatility and a potential breakout.
    Returns True if in a squeeze, False otherwise.
    """
    if not talib: return False
    df = _get_klines(symbol, limit=100) # Squeeze is better observed over a longer period
    if len(df) < 20: return False

    upper, middle, lower = talib.BBANDS(df['close'], timeperiod=20, nbdevup=2, nbdevdn=2, matype=0)
    
    # Squeeze condition: band width is at a low point relative to recent history
    band_width = upper - lower
    is_in_squeeze = band_width.iloc[-1] < band_width.rolling(100).min().iloc[-1] * 1.1
    
    return is_in_squeeze
