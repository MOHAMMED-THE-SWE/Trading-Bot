import pandas as pd
import numpy as np

def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window).mean()

def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)

    ma_up = up.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    ma_down = down.ewm(alpha=1/period, min_periods=period, adjust=False).mean()

    rs = ma_up / ma_down.replace(0, np.nan)
    out = 100 - (100 / (1 + rs))

    return out.fillna(0)

def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df["SMA34"] = sma(df["close"], 34)
    df["SMA150"] = sma(df["close"], 150)
    df["RSI14"] = rsi(df["close"], 14)

    df["cross_up_34"] = (df["close"] > df["SMA34"]) & (df["close"].shift(1) <= df["SMA34"].shift(1))
    df["cross_dn_34"] = (df["close"] < df["SMA34"]) & (df["close"].shift(1) >= df["SMA34"].shift(1))

    return df
