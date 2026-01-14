import numpy as np
import pandas as pd

# Technical indicators
from ta.trend import MACD, EMAIndicator, SMAIndicator, ADXIndicator, CCIIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, StochRSIIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator, MFIIndicator


def build_features(df, lookback=10):
    df = df.copy()

    # =========================
    # 1. Basic price structure
    # =========================
    df["ret"] = df["close"].pct_change()
    df["body"] = df["close"] - df["open"]
    df["range"] = df["high"] - df["low"]
    df["upper_wick"] = df["high"] - df[["open", "close"]].max(axis=1)
    df["lower_wick"] = df[["open", "close"]].min(axis=1) - df["low"]

    df["spread_pct"] = df["spread"] / df["close"]
    df["range_pct"] = df["range"] / df["close"]
    df["body_pct"] = df["body"] / (df["range"] + 1e-6)

    # =========================
    # 2. Lagged returns
    # =========================
    for i in range(1, 6):
        df[f"ret_lag_{i}"] = df["ret"].shift(i)

    # =========================
    # 3. Rolling statistics
    # =========================
    df["ret_mean"] = df["ret"].rolling(lookback).mean()
    df["ret_std"] = df["ret"].rolling(lookback).std()
    df["range_mean"] = df["range"].rolling(lookback).mean()

    # =========================
    # 4. Trend indicators
    # =========================
    df["ema_fast"] = EMAIndicator(df["close"], window=5).ema_indicator()
    df["ema_slow"] = EMAIndicator(df["close"], window=20).ema_indicator()
    df["ema_diff"] = df["ema_fast"] - df["ema_slow"]

    df["sma_20"] = SMAIndicator(df["close"], window=20).sma_indicator()

    macd = MACD(df["close"])
    df["macd"] = macd.macd()
    df["macd_signal"] = macd.macd_signal()
    df["macd_hist"] = macd.macd_diff()

    df["adx"] = ADXIndicator(df["high"], df["low"], df["close"], window=14).adx()
    df["cci"] = CCIIndicator(df["high"], df["low"], df["close"], window=20).cci()

    # =========================
    # 5. Momentum indicators
    # =========================
    df["rsi"] = RSIIndicator(df["close"], window=14).rsi()

    stoch = StochasticOscillator(df["high"], df["low"], df["close"])
    df["stoch_k"] = stoch.stoch()
    df["stoch_d"] = stoch.stoch_signal()

    stoch_rsi = StochRSIIndicator(df["close"], window=14)
    df["stoch_rsi"] = stoch_rsi.stochrsi()
    df["stoch_rsi_k"] = stoch_rsi.stochrsi_k()
    df["stoch_rsi_d"] = stoch_rsi.stochrsi_d()

    # =========================
    # 6. Volatility indicators
    # =========================
    df["atr"] = AverageTrueRange(df["high"], df["low"], df["close"], window=14).average_true_range()

    bb = BollingerBands(df["close"], window=20, window_dev=2)
    df["bb_up"] = bb.bollinger_hband()
    df["bb_low"] = bb.bollinger_lband()
    df["bb_mid"] = bb.bollinger_mavg()
    df["bb_width"] = df["bb_up"] - df["bb_low"]

    # =========================
    # 7. Volume indicators
    # =========================
    # df["obv"] = OnBalanceVolumeIndicator(df["close"], df["volume"]).on_balance_volume()
    # df["mfi"] = MFIIndicator(df["high"], df["low"], df["close"], df["volume"], window=14).money_flow_index()

    # =========================
    # 8. VWAP
    # =========================
    # df["vwap"] = (df["close"] * df["volume"]).cumsum() / (df["volume"].cumsum() + 1e-6)
    # df["dist_vwap"] = df["close"] - df["vwap"]

    # =========================
    # 9. Breakout structure
    # =========================
    df["rolling_high"] = df["high"].rolling(lookback).max()
    df["rolling_low"] = df["low"].rolling(lookback).min()
    df["dist_high"] = df["rolling_high"] - df["close"]
    df["dist_low"] = df["close"] - df["rolling_low"]

    # =========================
    # 10. Regime features
    # =========================
    df["volatility"] = df["ret"].rolling(20).std()
    df["vol_regime"] = df["volatility"] / (df["volatility"].rolling(100).mean() + 1e-6)
    df["trend_regime"] = (df["ema_fast"] > df["ema_slow"]).astype(int)

    # =========================
    # 11. Time-of-day features
    # =========================
    df["hour"] = df.index.hour
    df["minute"] = df.index.minute
    df["day_of_week"] = df.index.dayofweek

    # =========================
    # 12. Interaction features
    # =========================
    df["body_vs_range"] = df["body"] / (df["range"] + 1e-6)
    df["wick_ratio"] = df["upper_wick"] / (df["lower_wick"] + 1e-6)
    df["momentum_vol"] = df["ret_mean"] / (df["ret_std"] + 1e-6)
    df["ema_diff_norm"] = df["ema_diff"] / (df["atr"] + 1e-6)

    # =========================
    # 13. Target variable
    # =========================
    df["future_ret"] = df["close"].shift(-1) / df["close"] - 1
    # df["target"] = (df["future_ret"] > df["atr"] * 0.1).astype(int)

    df["target"] = (df["future_ret"] > 0).astype(int)

    # =========================
    # 14. Cleanup
    # =========================
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    df["target"] = df["target"].astype(int)

    return df


def show_feature_importance(model, df):
    importance = model.feature_importances_
    features = df.drop(columns=["target"]).columns

    imp_df = pd.DataFrame({
        "feature": features,
        "importance": importance
    }).sort_values("importance", ascending=False)

    # print(imp_df)
    return imp_df
