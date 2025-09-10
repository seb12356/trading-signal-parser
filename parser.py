from transformers import T5ForConditionalGeneration, T5Tokenizer
import torch
import re
import json


class SignalParser:
    def __init__(self, model_path):
        self.model = T5ForConditionalGeneration.from_pretrained(model_path)
        self.tokenizer = T5Tokenizer.from_pretrained(model_path)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()

    def _replace_numbers_with_placeholders(self, text):
        # Skip single digits that aren't part of larger numbers
        text = re.sub(r'(?<![\d.])(\d)(?![\d.])', '', text)

        number_pattern = re.compile(r"\d+(?:\.\d+)?")
        counter = [1]
        mapping = {}

        def replacer(match):
            number = match.group(0)

            # Reuse placeholder if we've seen this number before
            for placeholder, existing_num in mapping.items():
                if existing_num == number:
                    return placeholder

            placeholder = f"num{counter[0]}"
            counter[0] += 1
            mapping[placeholder] = number
            return placeholder

        processed_text = number_pattern.sub(replacer, text)
        return processed_text, mapping

    def _restore_placeholders(self, text, mapping):
        for placeholder, number in mapping.items():
            text = text.replace(placeholder, number)
        return text

    def parse(self, raw_text, max_tokens=256):
        processed_text, mapping = self._replace_numbers_with_placeholders(raw_text)
        prompt = f"parse signal: {processed_text}"

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        outputs = self.model.generate(**inputs, max_new_tokens=max_tokens)
        decoded = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        restored = self._restore_placeholders(decoded, mapping)

        return {
            "raw_input": raw_text.strip(),
            "prediction": restored.strip(),
            "placeholder_map": mapping
        }


def prepare_training_example(example):
    """Convert raw signal to training format"""
    raw_text = example["raw"]

    # Replace numbers with placeholders
    number_pattern = re.compile(r"\d+(?:\.\d+)?")
    placeholder_counter = [1]
    placeholder_mapping = {}

    def replacer(match):
        number = match.group(0)
        start = match.start()
        prefix = raw_text[max(0, start - 10):start].lower()

        # Don't replace TP labels like "1", "2" after "TP"
        if re.search(r"(tp|target|profit)\s*[:\-]?\s*$", prefix) and len(number) <= 2:
            return number

        # Reuse existing placeholder
        for k, v in placeholder_mapping.items():
            if v == number:
                return k

        placeholder = f"num{placeholder_counter[0]}"
        placeholder_counter[0] += 1
        placeholder_mapping[placeholder] = number
        return placeholder

    text_with_placeholders = number_pattern.sub(replacer, raw_text)

    def find_placeholder_for_value(value, mapping):
        value = str(round(float(value), 4))
        for k, v in mapping.items():
            if round(float(v), 4) == round(float(value), 4):
                return k
        return None

    # Convert entry values
    entry_placeholders = []
    for e in example.get("entry", []):
        p = find_placeholder_for_value(e, placeholder_mapping)
        if p:
            entry_placeholders.append(p)

    # Convert TP values
    tp_placeholders = []
    for t in example.get("tp", []):
        p = find_placeholder_for_value(t, placeholder_mapping)
        if p:
            tp_placeholders.append(p)

    # Convert SL value
    sl_placeholder = None
    if example.get("sl") is not None:
        sl_placeholder = find_placeholder_for_value(example["sl"], placeholder_mapping)

    return {
        "input_text": f"parse signal: {text_with_placeholders}",
        "target_text": json.dumps({
            "symbol": str(example["symbol"]),
            "direction": str(example["direction"]),
            "position_type": str(example["position_type"]),
            "entry": entry_placeholders if entry_placeholders else [],
            "sl": sl_placeholder if sl_placeholder else "",
            "tp": tp_placeholders if tp_placeholders else []
        }, ensure_ascii=False)}


# Rule-based parser for comparison
def parse_signal_rules(text):
    """Simple rule-based approach"""
    raw_text = text.strip()
    lowered_text = raw_text.lower()

    # Direction
    direction_match = re.search(r"\b(buy|sell)\b", lowered_text)
    direction = direction_match.group(1).upper() if direction_match else None

    # Symbol aliases
    symbol_aliases = {
        "gold": "XAUUSD",
        "xauusd": "XAUUSD",
        "nas100": "NAS",
        "us100": "NAS",
        "btc": "BTCUSD",
        "eth": "ETHUSD",
        "oil": "WTIUSD",}

    # Find symbol
    symbol = None
    if direction:
        after_dir = re.search(rf"\b{direction.lower()}\s+([A-Z]+[A-Z0-9]*)", text)
        if after_dir:
            symbol_candidate = after_dir.group(1).lower()
            symbol = symbol_aliases.get(symbol_candidate, symbol_candidate.upper())

    if not symbol:
        for alias, norm in symbol_aliases.items():
            if alias in lowered_text:
                symbol = norm
                break

    # Price extraction
    keyword_mapping = {
        "tp": ["tp", "tp1", "tp2", "tp3", "take profit"],
        "stoploss": ["sl", "stoploss", "stop loss"],
        "entry": ["entry", "entry price"]}

    all_keywords = [(label, kw.lower()) for label, kws in keyword_mapping.items() for kw in kws]
    all_keywords.sort(key=lambda x: -len(x[1]))

    number_pattern = re.compile(r"\b\d+\.\d+|\b\d{4,}\b", re.IGNORECASE)
    label_map = {"tp": [], "entry": [], "stoploss": []}

    for match in number_pattern.finditer(text):
        num = float(match.group())
        start = match.start()
        context = text[max(0, start - 50):start].lower()

        best_label = None
        best_pos = -1
        for label, keyword in all_keywords:
            pos = context.rfind(keyword)
            if pos > best_pos:
                best_label = label
                best_pos = pos

        if best_label:
            label_map[best_label].append(num)

    entry_value = None
    if direction == "BUY" and label_map["entry"]:
        entry_value = max(label_map["entry"])
    elif direction == "SELL" and label_map["entry"]:
        entry_value = min(label_map["entry"])

    stoploss = label_map["stoploss"][0] if label_map["stoploss"] else None
    tps = label_map["tp"][:5] + [None] * (5 - len(label_map["tp"]))

    return {
        "symbol": symbol,
        "direction": direction,
        "entry": entry_value,
        "sl": stoploss,
        "tp1": tps[0],
        "tp2": tps[1],
        "tp3": tps[2],
        "tp4": tps[3],
        "tp5": tps[4],
        "raw": raw_text
    }
