import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta


def initialize_mt5():
    if not mt5.initialize():
        raise RuntimeError("MT5 initialization failed")
    print("MT5 initialized")


def load_data(symbol, timeframe, days=365):
    initialize_mt5()

    timeframe_map = {
        "M15": mt5.TIMEFRAME_M15,
        "M5": mt5.TIMEFRAME_M5,
        'H1': mt5.TIMEFRAME_H1,
        'M30': mt5.TIMEFRAME_M30,
        'H4': mt5.TIMEFRAME_H4,
    }

    tf = timeframe_map[timeframe]

    date_from = datetime.now() - timedelta(days=days)
    date_to = datetime.now()

    rates = mt5.copy_rates_range(symbol, tf, date_from, date_to)

    if rates is None or len(rates) == 0:
        raise RuntimeError(f"Failed to load data for {symbol}")

    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    df.index = df.index.tz_localize('UTC').tz_convert('Europe/Sofia')


    return df

