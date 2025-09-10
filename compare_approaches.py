from parser import parse_signal_rules
import json


def compare_parsing_methods():
    """Compare different parsing approaches on same data"""

    # Test cases with known correct answers
    test_cases = [
        {
            "text": "BUY XAUUSD 1850\nTP: 1860\nSL: 1840",
            "expected": {
                "symbol": "XAUUSD",
                "direction": "BUY",
                "entry": 1850,
                "tp": [1860],
                "sl": 1840
            }
        },
        {
            "text": "SELL EURUSD 1.0950\nTP1: 1.0900\nTP2: 1.0850\nSL: 1.1000",
            "expected": {
                "symbol": "EURUSD",
                "direction": "SELL",
                "entry": 1.0950,
                "tp": [1.0900, 1.0850],
                "sl": 1.1000
            }
        },
        {
            "text": "gold sell now\nsl: 1860\ntp1: 1840\ntp2: 1830",
            "expected": {
                "symbol": "XAUUSD",
                "direction": "SELL",
                "tp": [1840, 1830],
                "sl": 1860
            }
        }
    ]

    print("Parsing Method Comparison")
    print("=" * 50)

    for i, test in enumerate(test_cases):
        print(f"\nTest {i + 1}:")
        print(f"Input: {test['text']}")
        print(f"Expected: {test['expected']}")

        # Rule-based parsing
        rules_result = parse_signal_rules(test['text'])
        print(f"Rules result: {rules_result}")

        # Calculate accuracy for this test
        correct_fields = 0
        total_fields = 0

        for field in ['symbol', 'direction', 'entry', 'sl']:
            if field in test['expected']:
                total_fields += 1
                if rules_result.get(field) == test['expected'][field]:
                    correct_fields += 1

        accuracy = correct_fields / total_fields if total_fields > 0 else 0
        print(f"Accuracy: {accuracy:.2%}")
        print("-" * 30)


if __name__ == "__main__":
    compare_parsing_methods()