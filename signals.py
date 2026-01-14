import pandas as pd


# on bar
# def generate_signals(df):
#     df = df.copy()
#
#     # Previous bar values
#     df["prev_high"] = df["high"].shift(1)
#     df["prev_low"] = df["low"].shift(1)
#     df["prev_close"] = df["close"].shift(1)
#
#     # Bar before previous
#     df["prev2_close"] = df["close"].shift(2)
#
#     # Conditions for LONG
#     cond_long_1 = df["close"] > df["prev_high"]          # current close breaks above prev high
#     cond_long_2 = df["prev_high"] > df["prev2_close"]    # prev bar showed strength
#
#     # Conditions for SHORT
#     cond_short_1 = df["close"] < df["prev_low"]          # current close breaks below prev low
#     cond_short_2 = df["prev_low"] < df["prev2_close"]    # prev bar showed weakness
#
#     df["signal"] = 0
#     df.loc[cond_long_1 & cond_long_2, "signal"] = 1
#     df.loc[cond_short_1 & cond_short_2, "signal"] = -1
#
#     return df

# on tick
def generate_signals(df):
    df = df.copy()

    df["prev_high"] = df["high"].shift(1)
    df["prev_low"] = df["low"].shift(1)
    df["prev_close"] = df["close"].shift(1)
    df["prev2_close"] = df["close"].shift(2)

    # Tick-equivalent breakout using bar extremes
    cond_long_1 = df["high"] > df["prev_high"]
    cond_long_2 = df["prev_high"] > df["prev2_close"]

    cond_short_1 = df["low"] < df["prev_low"]
    cond_short_2 = df["prev_low"] < df["prev2_close"]

    df["signal"] = 0
    df.loc[cond_long_1 & cond_long_2, "signal"] = 1
    df.loc[cond_short_1 & cond_short_2, "signal"] = -1

    return df


def generate_model_signals(df, model, long_thr=0.55, short_thr=0.45, vol_filter=True, vol_threshold=0.8):
    df = df.copy()
    df = df.drop(columns=["future_ret"])

    X = df.drop(columns=["target"])
    df["pred"] = model.predict_proba(X)[:, 1]

    # Signal strength (confidence)
    df["signal_strength"] = df["pred"] - 0.5

    # Base signal logic
    df["signal"] = 0
    df.loc[df["pred"] > long_thr, "signal"] = 1
    df.loc[df["pred"] < short_thr, "signal"] = -1

    # Optional volatility regime filter
    if vol_filter and "vol_regime" in df.columns:
        df.loc[df["vol_regime"] < vol_threshold, "signal"] = 0

    return df

