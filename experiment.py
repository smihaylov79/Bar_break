from ML.features import build_features
from ML.trainer import train_xgb, train_test_split_time
from backtest import backtest
from loader import load_data
from signals import generate_model_signals


def run_experiment(symbol, timeframe, days, stop, t_prof, long_thr, short_thr, vol_filt, vol_thr):
    df = load_data(symbol, timeframe, days)
    df_feat = build_features(df)

    train_df, test_df = train_test_split_time(df_feat)
    model = train_xgb(train_df)

    df_signals = generate_model_signals(df_feat, model, long_thr, short_thr, vol_filt, vol_thr)

    split = len(train_df)
    signals_train = df_signals.iloc[:split]
    signals_test = df_signals.iloc[split:]

    df_bt_train, trades_train = backtest(signals_train, stop, t_prof)
    df_bt_test, trades_test = backtest(signals_test, stop, t_prof)

    trades_train["direction"] = trades_train["side"].map({"long": 1, "short": -1})
    trades_test["direction"] = trades_test["side"].map({"long": 1, "short": -1})

    trades_train["pnl"] = (trades_train["exit_price"] - trades_train["entry_price"]) * trades_train["direction"]
    trades_test["pnl"] = (trades_test["exit_price"] - trades_test["entry_price"]) * trades_test["direction"]

    # Compute metrics
    train_pf = compute_profit_factor(trades_train)
    test_pf = compute_profit_factor(trades_test)

    train_wr = compute_win_rate(trades_train)
    test_wr = compute_win_rate(trades_test)

    return {
        "train_pf": train_pf,
        "test_pf": test_pf,
        "train_wr": train_wr,
        "test_wr": test_wr,
        "params": {
            "stop": stop,
            "t_prof": t_prof,
            "long_thr": long_thr,
            "short_thr": short_thr,
            "vol_thr": vol_thr
        }
    }


def optimize():
    results = []

    long_thrs = [0.55, 0.60, 0.65]
    short_thrs = [0.45, 0.40, 0.35]
    vol_thrs = [0.8, 0.9, 1.0]
    stops = [8, 10, 12]
    tps = [16, 20, 24]

    for long_thr in long_thrs:
        for short_thr in short_thrs:
            for vol_thr in vol_thrs:
                for stop in stops:
                    for tp in tps:
                        res = run_experiment(
                            symbol='[SP500]',
                            timeframe='M5',
                            days=40,
                            stop=stop,
                            t_prof=tp,
                            long_thr=long_thr,
                            short_thr=short_thr,
                            vol_filt=True,
                            vol_thr=vol_thr
                        )
                        results.append(res)

    # Sort by test profit factor (descending)
    results = sorted(results, key=lambda x: x["test_pf"], reverse=True)

    return results


def compute_profit_factor(trades):
    if len(trades) == 0:
        return 0.0

    gross_profit = trades[trades["pnl"] > 0]["pnl"].sum()
    gross_loss = trades[trades["pnl"] < 0]["pnl"].sum()

    if gross_loss == 0:
        return float('inf')

    return gross_profit / abs(gross_loss)


def compute_win_rate(trades):
    if len(trades) == 0:
        return 0.0

    wins = (trades["pnl"] > 0).sum()
    return wins / len(trades)


def compute_expectancy(trades):
    if len(trades) == 0:
        return 0.0
    return trades["pnl"].mean()


def compute_avg_win_loss(trades):
    wins = trades[trades["pnl"] > 0]["pnl"]
    losses = trades[trades["pnl"] < 0]["pnl"]

    avg_win = wins.mean() if len(wins) > 0 else 0.0
    avg_loss = losses.mean() if len(losses) > 0 else 0.0

    return avg_win, avg_loss


best = optimize()[:10]
for r in best:
    print(r)
