import time
from indicators import compute_indicators
from broker import fetch_bars, submit_market_order, get_position

SYMBOL = "BTC/USD"
TIMEFRAME = "15Min"   # for faster testing
LOOKBACK = 300
QTY = 1
DRY_RUN = True      # True = just print signals, False = send to paper account

state = {"position": None, "entry_price": None, "last_bar_time": None}

while True:
    try:
        # Fetch latest bars
        bars = fetch_bars(SYMBOL, timeframe=TIMEFRAME, limit=LOOKBACK)
        bars = bars.dropna()
        bars = compute_indicators(bars)
        last_time = bars.index[-1]

        # Show heartbeat log
        print(f"[{time.strftime('%X')}] Fetched {len(bars)} bars. Last bar at {last_time}.")

        if state["last_bar_time"] is None or last_time != state["last_bar_time"]:
            row = bars.iloc[-1]
            prev = bars.iloc[-2]

            # Show current Alpaca position
            pos = get_position(SYMBOL)
            print("Current Alpaca position:", pos)

            # Exit rule
            if state["position"] == "LONG" and row["cross_dn_34"]:
                if DRY_RUN:
                    print(f"DRY: Closing LONG at {row['close']}")
                else:
                    submit_market_order(SYMBOL, QTY, side="sell")
                    print(f"Closed LONG at {row['close']}")
                state = {"position": None, "entry_price": None, "last_bar_time": last_time}

            elif state["position"] == "SHORT" and row["cross_up_34"]:
                if DRY_RUN:
                    print(f"DRY: Closing SHORT at {row['close']}")
                else:
                    submit_market_order(SYMBOL, QTY, side="buy")
                    print(f"Closed SHORT at {row['close']}")
                state = {"position": None, "entry_price": None, "last_bar_time": last_time}

            # Entry rule
            if state["position"] is None:
                rsi_ok = 30 < row["RSI14"] < 60
                if row["close"] > row["SMA150"] and row["cross_up_34"] and rsi_ok:
                    if DRY_RUN:
                        print(f"DRY: Enter LONG at {row['close']}")
                    else:
                        submit_market_order(SYMBOL, QTY, side="buy")
                        print(f"Entered LONG at {row['close']}")
                    state.update({"position": "LONG", "entry_price": row["close"], "last_bar_time": last_time})

                elif row["close"] < row["SMA150"] and row["cross_dn_34"] and rsi_ok:
                    if DRY_RUN:
                        print(f"DRY: Enter SHORT at {row['close']}")
                    else:
                        submit_market_order(SYMBOL, QTY, side="sell")
                        print(f"Entered SHORT at {row['close']}")
                    state.update({"position": "SHORT", "entry_price": row["close"], "last_bar_time": last_time})

            state["last_bar_time"] = last_time
        else:
            print(f"[{time.strftime('%X')}] No new bar yet.")

    except Exception as e:
        print("Error in loop:", e)

    time.sleep(15)
