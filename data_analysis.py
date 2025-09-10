import json
import pandas as pd
from collections import Counter


def analyze_generated_data(data_file):
    """Analyze the synthetic dataset"""

    with open(data_file, 'r') as f:
        data = json.load(f)

    print(f"Dataset Analysis: {len(data)} samples")
    print("=" * 40)

    # Symbol distribution
    symbols = [item.get('symbol') for item in data if item.get('symbol')]
    symbol_counts = Counter(symbols)
    print("\nSymbol distribution:")
    for symbol, count in symbol_counts.most_common():
        print(f"  {symbol}: {count}")

    # Direction distribution
    directions = [item.get('direction') for item in data if item.get('direction')]
    direction_counts = Counter(directions)
    print("\nDirection distribution:")
    for direction, count in direction_counts.items():
        print(f"  {direction}: {count}")

    # TP count distribution
    tp_counts = []
    for item in data:
        if item.get('tp'):
            tp_counts.append(len(item['tp']))

    print("\nTake Profit count distribution:")
    tp_counter = Counter(tp_counts)
    for count, freq in sorted(tp_counter.items()):
        print(f"  {count} TPs: {freq} samples")

    # Text length distribution
    text_lengths = [len(item.get('raw', '')) for item in data]
    print(f"\nText length stats:")
    print(f"  Average: {sum(text_lengths) / len(text_lengths):.1f} chars")
    print(f"  Min: {min(text_lengths)} chars")
    print(f"  Max: {max(text_lengths)} chars")

    # Missing data analysis
    missing_sl = sum(1 for item in data if item.get('sl') is None)
    missing_entry = sum(1 for item in data if not item.get('entry'))

    print(f"\nMissing data:")
    print(f"  No SL: {missing_sl} samples ({missing_sl / len(data):.1%})")
    print(f"  No entry: {missing_entry} samples ({missing_entry / len(data):.1%})")


def show_sample_texts(data_file, num_samples=5):
    """Show some example generated texts"""

    with open(data_file, 'r') as f:
        data = json.load(f)

    print(f"\nSample generated texts:")
    print("=" * 40)

    import random
    samples = random.sample(data, min(num_samples, len(data)))

    for i, sample in enumerate(samples):
        print(f"\nSample {i + 1}:")
        print(f"Text: {sample.get('raw', 'N/A')}")
        print(f"Label: {sample.get('symbol')} {sample.get('direction')}")
        print("-" * 30)


if __name__ == "__main__":
    # Analyze the dataset if it exists
    try:
        analyze_generated_data("synthetic_signals.json")
        show_sample_texts("synthetic_signals.json")
    except FileNotFoundError:
        print("Run generate_data.py first to create the dataset")