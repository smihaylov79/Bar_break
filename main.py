import time
from datetime import datetime

from backtest import backtest
from charts import charts
from loader import load_data
from signals import generate_signals, generate_model_signals

import matplotlib

from statistics import print_stats

matplotlib.use("TkAgg")   # or "Qt5Agg"

import matplotlib.pyplot as plt
from loader import load_data
from ML.features import build_features, show_feature_importance
from ML.trainer import train_xgb, train_test_split_time
from ML.evaluate import evaluate_xgb
from ML.trainer import train_xgb
from ML.features import build_features
from backtest import backtest
from execute_trades import *



# main for test
def main(symbol, timeframe, days, stop, t_prof, long_thr, short_thr, vol_filt, vol_thr):
    df = load_data(symbol, timeframe, days)

    df_feat = build_features(df)

    train_df, test_df = train_test_split_time(df_feat)

    model = train_xgb(train_df)

    # 1. Generate signals for the full dataset
    df_signals = generate_model_signals(df_feat, model, long_thr, short_thr, vol_filt, vol_thr)

    # 2. Split signals into train/test using the same index
    split = len(train_df)
    signals_train = df_signals.iloc[:split]
    signals_test = df_signals.iloc[split:]

    # 3. Backtest separately
    df_bt_train, trades_train = backtest(signals_train, stop, t_prof)
    df_bt_test, trades_test = backtest(signals_test, stop, t_prof)

    print("===== TRAINING PERIOD STATS =====")
    print_stats(trades_train)

    print("\n===== TEST PERIOD STATS =====")
    print_stats(trades_test)

    trades_train["trade_duration"] = trades_train["exit_time"] - trades_train["entry_time"]
    trades_test["trade_duration"] = trades_test["exit_time"] - trades_test["entry_time"]

    accuracy, test_eval  = evaluate_xgb(model, test_df)

    # ft_importance = show_feature_importance(model, df_feat)

    print("\nModel accuracy:", accuracy)
    # print("Feature importance:", ft_importance)
    # charts(df_bt)
    charts(df_bt_test)

# main for executing trades
def live_trading_loop(model, symbol, timeframe, sl, tp, long_threshold, short_threshold):
    while True:
        # 1. Load the most recent data
        df = load_data(symbol, timeframe, days=2)

        # 2. Build features
        df_feat = build_features(df)

        # 3. Take the last row (latest candle)
        latest = df_feat.iloc[-1:].copy()

        # 4. Prepare features for prediction
        cols_to_drop = [c for c in ["target", "future_ret"] if c in latest.columns]
        latest = latest.drop(columns=cols_to_drop)

        # 5. Predict probability
        pred = model.predict_proba(latest)[0, 1]
        print(f"{datetime.now()} - Prediction: {pred:.4f}")

        # 6. Check margin availability (50% rule)
        if can_open_new_trade(max_margin_ratio=0.5):

            # 7. Apply thresholds
            if pred > long_threshold:
                execute_trade(symbol, "long", sl, tp)
                print("LONG executed")

            elif pred < short_threshold:
                execute_trade(symbol, "short", sl, tp)
                print("SHORT executed")

            else:
                print("No tradable signal")

        else:
            print("⛔ Trade blocked: margin usage above 50% of equity")

        # 8. Sleep until next candle
        time.sleep(300)  # 5 minutes for M5



# for tests
# if __name__ == "__main__":
#     symbol = '[SP500]'
#     timeframe = 'M5'
#     days = 50
#     sl = 15
#     tp = 45
#     long_threshold = 0.52
#     short_threshold = 0.3
#     volat_filter = False
#     volatility_threshold = 0.6
#
#     main(symbol, timeframe, days, sl, tp, long_threshold, short_threshold, volat_filter, volatility_threshold)

# for TRADING
if __name__ == "__main__":
    symbol = '[SP500]'
    timeframe = 'M5'
    days = 50
    sl = 1500
    tp = 4500
    long_threshold = 0.52
    short_threshold = 0.48

    # 1. Load historical data
    df = load_data(symbol, timeframe, days)

    # 2. Build features
    df_feat = build_features(df)

    # 3. Train model
    model = train_xgb(df_feat)

    # 4. Start live trading loop
    live_trading_loop(model, symbol, timeframe, sl, tp, long_threshold, short_threshold)
