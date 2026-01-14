import matplotlib
matplotlib.use("TkAgg")   # or "Qt5Agg"

import matplotlib.pyplot as plt

# def charts(df):
#     plt.figure(figsize=(14, 6))
#     plt.plot(df["close"], label="Close")
#
#     plt.scatter(df.index[df["signal"] == 1], df["close"][df["signal"] == 1],
#                 color="green", marker="^", label="LONG")
#
#     plt.scatter(df.index[df["signal"] == -1], df["close"][df["signal"] == -1],
#                 color="red", marker="v", label="SHORT")
#
#     plt.legend()
#     plt.show()


def charts(df):
    plt.figure(figsize=(14, 6))

    # Price chart
    plt.plot(df["close"], label="Close", color="blue", alpha=0.6)

    # Entry markers
    plt.scatter(df.index[df["signal"] == 1], df["close"][df["signal"] == 1],
                color="green", marker="^", label="LONG")

    plt.scatter(df.index[df["signal"] == -1], df["close"][df["signal"] == -1],
                color="red", marker="v", label="SHORT")

    # Equity curve on secondary axis
    ax1 = plt.gca()
    ax2 = ax1.twinx()
    ax2.plot(df["equity"], color="orange", label="Equity", alpha=0.7)

    # Legends
    ax1.legend(loc="upper left")
    ax2.legend(loc="upper right")

    plt.title("Price + Equity Curve")
    plt.show()
