import json
import random
from typing import List, Dict

SYMBOLS = ["XAUUSD", "EURUSD", "GBPUSD", "BTCUSD", "USDJPY"]
BUY_WORDS = ["buy", "long", "go long", "enter long", "bullish"]
SELL_WORDS = ["sell", "short", "go short", "enter short", "bearish"]

# Various message templates traders actually use
TEMPLATES = [
    "{symbol} {direction}\nEntry {entry}\nSL {sl}\nTP {tp1}, {tp2}, {tp3}",
    "{direction} SIGNAL on {symbol}\nEntry: {entry} - {entry_2}\nStoploss: {sl}\nTake profit:\n{tp1}\n{tp2}\n{tp3}",
    "{symbol} {direction}\nTP1 - {tp1}PIPS\nTP2 - {tp2}PIPS\nSL {sl}\nENTRY {entry}",
    "BUY {symbol} NOW\n\nTP {tp1}\nSL {sl}\n\nEntry: {entry_2}-{entry}",
    "High risk\nSell limit {symbol}  @ {entry_2}-{entry}\n\nTP {tp1}\nTP {tp2}\nSL  {sl}",
    "{symbol} {direction} now @ {entry}-{entry_2}\n\nsl:{sl}\n\ntp1:{tp1}\ntp2:{tp2}",
    "{direction} {symbol} now\nTP1 {tp1}\nTP2 {tp2}\nStop loss {sl}\nEnter between {entry_2} & {entry}",
    "Entry for #{symbol}: {entry}\nTP zones: {tp1}, {tp2}\nSL: {sl}\n#forex #trading",
    "{symbol} signal\nLet's buy around {entry}\nTake profits:\n{tp1}\n{tp2}\nStop loss? {sl}",
    "{symbol} {direction} Entry:{entry} SL:{sl} TP1:{tp1} TP2:{tp2}",
    "Trade setup:\n{symbol}\nBuy Zones: {entry_2}, {entry}\nStop: {sl}\nTargets: {tp1}, {tp2}, {tp3}",
    "BUY {symbol}\nEntry: {entry}\nTPs {tp1}, {tp2}, {tp3}\nSL {sl}",
    "{symbol} hovering around {entry}...\nTime to {direction}?\nTP: {tp1}\nSL: {sl}",
    "TRADE ALERT - {symbol} - {direction}\nENTRY >> {entry}\nSTOP >> {sl}\nTARGETS >> {tp1} | {tp2}",
    "yo {symbol} is a buy at {entry}, tp like {tp1} or {tp2}, and play it safe with {sl}",
    "{symbol} [{direction}]\n(entry ~{entry})\n(TP:{tp1}, {tp2})\n[SL:{sl}]",
    "{symbol} {direction}\nTP1 {tp1}\nTP2 {tp2}\nTP3 {tp3}\nSL {sl}\n(E): {entry}",
    "{symbol} {direction} NOW\nSL {sl}\nTP1 {tp1}\nTP2 {tp2}",
    "{symbol} is flying!\nLet's {direction} now!\nTake profits at {tp1} & {tp2}\nStop loss = {sl}",
    "{symbol} {direction} TP:{tp1} SL:{sl} Don't miss out!",
    "buy gold now\nentry: {entry}\ntp1: {tp1}, tp2: {tp2}\nsl: {sl}",
    "gold sell\nsl {sl}\ntp1 {tp1}\ntp2 {tp2}",
    "SELL GOLD\nSL {sl}\nTP {tp1}, {tp2}\nENTRY {entry}",
    "gold buy\nget in @ {entry}\ngo tp {tp1} / {tp2}\nstop {sl}",
    "gold looks hot\nbuy it now\nsl = {sl}, tp = {tp1}",
    "gold buy\nTP {tp1}\nSL {sl}",
]


def generate_price_levels(symbol: str, direction: str) -> Dict[str, float]:
    """Generate realistic prices for different symbols"""
    if symbol == "XAUUSD":
        entry = round(random.uniform(1900, 2000), 2)
        pip_size = 1
    elif symbol == "BTCUSD":
        entry = round(random.uniform(30000, 40000), 2)
        pip_size = 5
    elif symbol == "USDJPY":
        entry = round(random.uniform(130, 150), 2)
        pip_size = 0.1
    else:
        entry = round(random.uniform(1.1, 1.5), 5)
        pip_size = 0.0001

    entry_2 = round(entry - (pip_size * 10), 5)
    sl = round(entry - (pip_size * 20), 5) if direction == "BUY" else round(entry + (pip_size * 20), 5)
    tp1 = round(entry + (pip_size * 20), 5) if direction == "BUY" else round(entry - (pip_size * 20), 5)
    tp2 = round(entry + (pip_size * 40), 5) if direction == "BUY" else round(entry - (pip_size * 40), 5)
    tp3 = round(entry + (pip_size * 60), 5) if direction == "BUY" else round(entry - (pip_size * 60), 5)

    return {
        "entry": entry,
        "entry_2": entry_2,
        "sl": sl,
        "tp1": tp1,
        "tp2": tp2,
        "tp3": tp3
    }


def create_signal_sample() -> Dict:
    """Generate one training example"""
    symbol = random.choice(SYMBOLS)
    direction_words = BUY_WORDS + SELL_WORDS
    direction_word = random.choice(direction_words)

    if direction_word in BUY_WORDS:
        direction_label = "BUY"
    else:
        direction_label = "SELL"

    prices = generate_price_levels(symbol, direction_label)

    label = {
        "symbol": symbol,
        "direction": direction_label,
        "entry": prices["entry"],
        "sl": prices["sl"],
        "tp": [prices["tp1"], prices["tp2"], prices["tp3"]]
    }

    template = random.choice(TEMPLATES)
    text = template.format(
        symbol=symbol,
        direction=direction_word,
        entry=prices["entry"],
        entry_2=prices["entry_2"],
        sl=prices["sl"],
        tp1=prices["tp1"],
        tp2=prices["tp2"],
        tp3=prices["tp3"]
    )

    if "gold" in text.lower():
        label["symbol"] = "XAUUSD"

    return {"text": text, "label": label}


def create_advanced_signal():
    """Generate signals with variable TP counts"""
    entry_low = round(random.uniform(1.7, 200), 4)
    entry_high = round(entry_low + random.uniform(0.5, 5.0), 4)

    single_entry_mode = random.random() < 0.4
    if single_entry_mode:
        entry_text = f"{entry_low}"
        entry_json = [entry_low]
    else:
        entry_text = f"{entry_low}-{entry_high}"
        entry_json = [entry_low, entry_high]

    sl = round(entry_high + random.uniform(0.5, 3.0), 4)
    if random.random() < 0.15:
        sl = None
    sl_text = f"SL: {sl}" if sl is not None else ""

    tp_count = random.randint(1, 5)
    tp_list = []
    last_tp = entry_low - random.uniform(0.5, 1.5)
    for _ in range(tp_count):
        tp = round(last_tp - random.uniform(0.5, 2.0), 4)
        tp_list.append(tp)
        last_tp = tp

    currencies = [
        'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'NZDUSD', 'USDCAD',
        'EURGBP', 'EURJPY', 'GBPJPY', 'CHFJPY', 'EURAUD', 'AUDJPY', 'GBPCAD', 'NZDJPY',
        'USDZAR', 'USDSEK', 'XAUUSD', 'XAGUSD', 'WTIUSD',
        'BTCUSD', 'ETHUSD', 'LTCUSD', 'XRPUSD', 'ADAUSD', 'SOLUSD', 'BNBUSD', 'DOGEUSD',
        'USDCNH', 'EURTRY', 'EURNOK', 'AUDCAD', 'NZDCAD', 'CADJPY'
    ]
    directions = ['BUY', 'SELL']
    symbol = random.choice(currencies)
    direction = random.choice(directions)

    tp_formats = [
        lambda i, tp: f"TP{i + 1}: {tp}",
        lambda i, tp: f"TP {i + 1}: {tp}",
        lambda i, tp: f"Take Profit{i + 1} -> {tp}",
        lambda i, tp: f"tp{i + 1}:{tp}",
    ]

    tp_text_lines = [random.choice(tp_formats)(i, tp) for i, tp in enumerate(tp_list)]
    tp_text_block = "\n".join(tp_text_lines)

    templates = [
        "{symbol} {direction} at {entry_text}\n\n{sl_text}\n{tp_text_block}",
        "Trade {symbol} {direction}\nEntry: {entry_text}\n{tp_text_block}\n{sl_text}",
        "{symbol} - {direction}\nEntry Range: {entry_text}\n{tp_text_block}\nSL -> {sl_text}",
        "{direction} {symbol} between {entry_text}.\n{tp_text_block}\nSL: {sl_text}",
        "Entry for {symbol}: {entry_text}\nDirection: {direction}\nSL: {sl_text}\n{tp_text_block}",
    ]

    template = random.choice(templates)
    raw = template.format(
        symbol=symbol,
        direction=direction,
        entry_text=entry_text,
        sl=sl if sl is not None else "",
        sl_text=sl_text,
        tp_text_block=tp_text_block
    )

    return {
        "symbol": symbol,
        "direction": direction,
        "position_type": "market",
        "entry": entry_json,
        "sl": sl,
        "tp": tp_list,
        "raw": raw.strip()
    }


def augment_with_symbol_swaps(base_data, symbol_pool, variants_per_sample=2):
    """Create variations by swapping symbols"""
    import copy
    import re

    symbol_aliases = {
        "xauusd": ["xauusd", "XAUUSD", "gold", "GOLD"],
        "gold": ["xauusd", "XAUUSD", "gold", "GOLD"]
    }

    augmented_signals = []

    for signal in base_data:
        if not signal or not signal.get("symbol"):
            continue

        original_symbol = signal["symbol"].lower()
        valid_new_symbols = [s for s in symbol_pool if s != original_symbol]
        chosen_symbols = random.sample(valid_new_symbols, min(variants_per_sample, len(valid_new_symbols)))

        for sym in chosen_symbols:
            new_signal = copy.deepcopy(signal)
            new_signal["symbol"] = sym.upper() if sym != "gold" else "XAUUSD"

            # Update text
            raw = new_signal["raw"]
            aliases = symbol_aliases.get(original_symbol, [original_symbol, original_symbol.upper()])
            new_raw_symbol = sym.upper() if sym != "gold" else "GOLD"

            for alias in aliases:
                raw = re.sub(rf'\b{re.escape(alias)}\b', new_raw_symbol, raw, flags=re.IGNORECASE)

            new_signal["raw"] = raw
            augmented_signals.append(new_signal)

    return base_data + augmented_signals


if __name__ == "__main__":
    # Generate basic dataset
    basic_dataset = [create_signal_sample() for _ in range(500)]

    # Generate advanced dataset
    advanced_dataset = [create_advanced_signal() for _ in range(500)]

    # Combine and augment
    combined = basic_dataset + advanced_dataset

    symbol_pool = ["eurusd", "gbpusd", "usdjpy", "xauusd", "gold", "btcusd"]
    final_dataset = augment_with_symbol_swaps(combined, symbol_pool)

    with open("synthetic_signals.json", "w") as f:
        json.dump(final_dataset, f, indent=2)

    print(f"Generated {len(final_dataset)} training examples")