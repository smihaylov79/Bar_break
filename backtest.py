# backtest with entry point
import pandas as pd


def backtest(df, sl_points=10, tp_points=20, tick_size=0.25, spread=0.6):
    df = df.copy()

    balance = 0
    position = 0
    entry_price = 0
    entry_time = None

    equity_curve = []
    trades = []   # <--- trade log

    for i in range(len(df)):
        row = df.iloc[i]

        # Mark-to-market equity
        if position == 1:
            equity_curve.append(balance + (row["close"] - entry_price))
        elif position == -1:
            equity_curve.append(balance + (entry_price - row["close"]))
        else:
            equity_curve.append(balance)

        if i < 2:
            continue

        # ENTRY
        if position == 0:
            if row["signal"] == 1:
                position = 1
                entry_price = row["close"] + spread
                entry_time = row.name
            elif row["signal"] == -1:
                position = -1
                entry_price = row["close"] - spread
                entry_time = row.name

        # EXIT
        else:
            sl = sl_points * tick_size
            tp = tp_points * tick_size

            # LONG
            if position == 1:
                if row["low"] <= entry_price - sl:
                    exit_price = entry_price - sl
                    balance += (exit_price - entry_price)
                    trades.append([entry_time, row.name, "LONG", entry_price, exit_price])
                    position = 0

                elif row["high"] >= entry_price + tp:
                    exit_price = entry_price + tp
                    balance += (exit_price - entry_price)
                    trades.append([entry_time, row.name, "LONG", entry_price, exit_price])
                    position = 0

                elif row["signal"] == -1:
                    exit_price = row["close"]
                    balance += (exit_price - entry_price)
                    trades.append([entry_time, row.name, "LONG", entry_price, exit_price])
                    position = -1
                    entry_price = row["close"] - spread
                    entry_time = row.name

            # SHORT
            elif position == -1:
                if row["high"] >= entry_price + sl:
                    exit_price = entry_price + sl
                    balance += (entry_price - exit_price)
                    trades.append([entry_time, row.name, "SHORT", entry_price, exit_price])
                    position = 0

                elif row["low"] <= entry_price - tp:
                    exit_price = entry_price - tp
                    balance += (entry_price - exit_price)
                    trades.append([entry_time, row.name, "SHORT", entry_price, exit_price])
                    position = 0

                elif row["signal"] == 1:
                    exit_price = row["close"]
                    balance += (entry_price - exit_price)
                    trades.append([entry_time, row.name, "SHORT", entry_price, exit_price])
                    position = 1
                    entry_price = row["close"] + spread
                    entry_time = row.name

    df["equity"] = equity_curve

    # Convert trade log to DataFrame
    trades_df = pd.DataFrame(trades, columns=["entry_time", "exit_time", "side", "entry_price", "exit_price"])

    return df, trades_df



# simple backtest

# def backtest(df, sl_points=10, tp_points=20, tick_size=0.25, spread=1.0):
#     df = df.copy()
#
#     balance = 0
#     position = 0
#     entry_price = 0
#     equity_curve = []
#
#     for i in range(len(df)):
#         row = df.iloc[i]
#
#         # Mark-to-market equity
#         if position == 1:
#             equity_curve.append(balance + (row["close"] - entry_price))
#         elif position == -1:
#             equity_curve.append(balance + (entry_price - row["close"]))
#         else:
#             equity_curve.append(balance)
#
#         # Skip first rows
#         if i < 2:
#             continue
#
#         # ENTRY
#         if position == 0:
#             if row["signal"] == 1:
#                 position = 1
#                 entry_price = row["close"] + spread
#             elif row["signal"] == -1:
#                 position = -1
#                 entry_price = row["close"] - spread
#
#         # EXIT
#         else:
#             sl = sl_points * tick_size
#             tp = tp_points * tick_size
#
#             # LONG
#             if position == 1:
#                 if row["low"] <= entry_price - sl:
#                     balance -= sl
#                     position = 0
#                 elif row["high"] >= entry_price + tp:
#                     balance += tp
#                     position = 0
#                 elif row["signal"] == -1:  # opposite signal exit
#                     balance += (row["close"] - entry_price)
#                     position = -1
#                     entry_price = row["close"] - spread
#
#             # SHORT
#             elif position == -1:
#                 if row["high"] >= entry_price + sl:
#                     balance -= sl
#                     position = 0
#                 elif row["low"] <= entry_price - tp:
#                     balance += tp
#                     position = 0
#                 elif row["signal"] == 1:  # opposite signal exit
#                     balance += (entry_price - row["close"])
#                     position = 1
#                     entry_price = row["close"] + spread
#
#     df["equity"] = equity_curve
#     return df

