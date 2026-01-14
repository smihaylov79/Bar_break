import MetaTrader5 as mt5

def initialize_mt5():
    if not mt5.initialize():
        raise RuntimeError("MT5 initialization failed")


def prepare_symbol(symbol):
    info = mt5.symbol_info(symbol)
    if info is None:
        raise RuntimeError(f"Symbol {symbol} not found")

    if not info.visible:
        mt5.symbol_select(symbol, True)

    return info


def send_buy(symbol, lot=0.1, sl=None, tp=None):
    price = mt5.symbol_info_tick(symbol).ask

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 123456,
        "comment": "ML_LONG",
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)
    return result


def send_sell(symbol, lot=0.1, sl=None, tp=None):
    price = mt5.symbol_info_tick(symbol).bid

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 20,
        "magic": 123456,
        "comment": "ML_SHORT",
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    result = mt5.order_send(request)
    return result


def compute_sl_tp(symbol, entry_price, sl_points, tp_points, direction):
    point = mt5.symbol_info(symbol).point

    if direction == "long":
        sl = entry_price - sl_points * point
        tp = entry_price + tp_points * point
    else:
        sl = entry_price + sl_points * point
        tp = entry_price - tp_points * point

    return sl, tp


def has_open_position(symbol):
    positions = mt5.positions_get(symbol=symbol)
    return positions is not None and len(positions) > 0


def execute_trade(symbol, signal, sl_points, tp_points, lot=0.1):
    # Check margin availability
    if not can_open_new_trade(max_margin_ratio=0.5):
        print("⛔ Trade blocked: margin usage above 50% of equity")
        return

    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        print("❌ No tick data available")
        return

    if signal == "long":
        entry = tick.ask
        sl, tp = compute_sl_tp(symbol, entry, sl_points, tp_points, "long")
        result = send_buy(symbol, lot, sl, tp)
        print(f"📈 LONG executed @ {entry:.2f} | SL={sl:.2f} TP={tp:.2f}")
        print(result)

    elif signal == "short":
        entry = tick.bid
        sl, tp = compute_sl_tp(symbol, entry, sl_points, tp_points, "short")
        result = send_sell(symbol, lot, sl, tp)
        print(f"📉 SHORT executed @ {entry:.2f} | SL={sl:.2f} TP={tp:.2f}")
        print(result)



def can_open_new_trade(max_margin_ratio=0.5):
    account = mt5.account_info()
    if account is None:
        print("⚠️ Cannot read account info")
        return False

    used_margin = account.margin
    equity = account.equity

    allowed_margin = equity * max_margin_ratio
    print(f'Used margin: {used_margin}\nAllowed: {allowed_margin}')

    if used_margin <= allowed_margin:
        return True
    else:
        print(f"⛔ Margin limit reached: used {used_margin:.2f} > allowed {allowed_margin:.2f}")
        return False
