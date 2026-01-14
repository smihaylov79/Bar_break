def print_stats(trades):
    if len(trades) == 0:
        print("No trades executed.")
        return

    trades = trades.copy()
    trades["pnl"] = trades["exit_price"] - trades["entry_price"]
    trades.loc[trades["side"] == "SHORT", "pnl"] *= -1

    trades["duration"] = trades["exit_time"] - trades["entry_time"]

    total_trades = len(trades)
    wins = (trades["pnl"] > 0).sum()
    losses = (trades["pnl"] < 0).sum()

    win_rate = wins / total_trades if total_trades > 0 else 0
    avg_win = trades.loc[trades["pnl"] > 0, "pnl"].mean()
    avg_loss = trades.loc[trades["pnl"] < 0, "pnl"].mean()
    profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float("inf")

    max_win = trades["pnl"].max()
    max_loss = trades["pnl"].min()

    avg_duration = trades["duration"].mean()

    print("\n===== TRADING STATISTICS =====")
    print(f"Total trades:        {total_trades}")
    print(f"Wins:                {wins}")
    print(f"Losses:              {losses}")
    print(f"Win rate:            {win_rate:.2%}")
    print(f"Average win:         {avg_win:.4f}")
    print(f"Average loss:        {avg_loss:.4f}")
    print(f"Profit factor:       {profit_factor:.2f}")
    print(f"Max win:             {max_win:.4f}")
    print(f"Max loss:            {max_loss:.4f}")
    print(f"Average duration:    {avg_duration}")
    print("==============================\n")
