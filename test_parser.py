from parser import SignalParser, parse_signal_rules
import json


def test_model_vs_rules():
    """Compare ML model with rule-based approach"""

    # Load trained model
    try:
        parser = SignalParser('trained_model/')
        model_available = True
    except:
        print("Trained model not found, testing rules only")
        model_available = False

    test_signals = [
        """
        I'm BUYING XAUUSD NOW (3421.5- 3418.5)

        TP1: 3423.5
        TP2: 3425.5

        STOP LOSS: 3415.5
        """,

        """
        GOLD SELL 3340
        TP 3337
        TP 3334
        TP 3330
        SL 3358
        """,

        """
        EURUSD BUY
        Entry: 1.0850
        SL: 1.0800
        TP1: 1.0900
        TP2: 1.0950
        """,

        """
        buy gold now
        entry: 1850
        tp1: 1860, tp2: 1870
        sl: 1840
        """,

        """
        SELL BTCUSD 35000
        TP: 34000, 33000
        SL: 36000
        """]

    for i, signal in enumerate(test_signals):
        print(f"\n--- Test Signal {i + 1} ---")
        print("Input:")
        print(signal.strip())

        # Rule-based approach
        rules_result = parse_signal_rules(signal)
        print("\nRule-based result:")
        print(json.dumps(rules_result, indent=2))

        # ML model approach
        if model_available:
            ml_result = parser.parse(signal)
            print("\nML model result:")
            print("Prediction:", ml_result["prediction"])

        print("-" * 60)


def test_edge_cases():
    """Test tricky cases"""
    edge_cases = [
        "BUY GOLD - no prices given",
        "TP1: 1850, TP2: 1860, TP3: 1870 (no symbol or direction)",
        "XAUUSD going up, maybe buy around 1850?",
        "gold sell sl 1840 tp1:1860 tp2:1870 (wrong SL direction)",
        "Multiple symbols: BUY GOLD 1850, SELL EURUSD 1.0850"
    ]

    print("\n=== Edge Cases ===")
    for case in edge_cases:
        print(f"\nInput: {case}")
        result = parse_signal_rules(case)
        print(f"Parsed: {result}")


if __name__ == "__main__":
    test_model_vs_rules()
    test_edge_cases()

