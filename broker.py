from alpaca_trade_api.rest import REST, TimeFrame
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

API_KEY = os.getenv("ALPACA_KEY")
API_SECRET = os.getenv("ALPACA_SECRET")
BASE_URL = os.getenv("ALPACA_BASE", "https://paper-api.alpaca.markets/v2")

api = REST(API_KEY, API_SECRET, BASE_URL)

def fetch_bars(symbol, timeframe="1H", limit=300):
    if timeframe == "1H":
        tf = TimeFrame.Hour
    elif timeframe == "1Min":
        tf = TimeFrame.Minute
    else:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    bars = api.get_bars(symbol, tf, limit=limit).df
    bars = bars.rename(columns={"o":"open","h":"high","l":"low","c":"close","v":"volume"})
    if bars.index.tz is None:
        bars.index = bars.index.tz_localize("UTC")
    else:
        bars.index = bars.index.tz_convert("UTC")
    return bars

def get_position(symbol):
    try:
        pos = api.get_position(symbol)
        side = "LONG" if float(pos.qty) > 0 else "SHORT"
        qty = abs(int(float(pos.qty)))
        return {"side": side, "qty": qty, "avg_entry": float(pos.avg_entry_price)}
    except Exception:
        return None

def submit_market_order(symbol, qty, side="buy"):
    if side.lower() == "buy":
        return api.submit_order(symbol=symbol, qty=qty, side="buy", type="market", time_in_force="gtc")
    else:
        return api.submit_order(symbol=symbol, qty=qty, side="sell", type="market", time_in_force="gtc")
