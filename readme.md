# Financial Text Parser - Simple Repository Structure

## README.md
```markdown
# Financial Text Parser

Converts unstructured trading signal text into structured JSON using a fine-tuned T5 model.

## Problem

Trading signals come in messy formats like "BUY GOLD 1850, TP 1860, SL 1840" but automated systems need structured data. Manual parsing doesn't scale and misses edge cases.

## Solution

Fine-tuned T5 transformer that handles the text-to-JSON conversion. Uses placeholder substitution for numbers to improve model generalization across different price levels.

## Usage

```python
from parser import SignalParser

parser = SignalParser('trained_model/')
result = parser.parse("BUY XAUUSD 1850, TP 1860, SL 1840")
print(result['prediction'])
```

## Training

```bash
python generate_data.py
python train_model.py
```

## Files

- `parser.py` - Main parsing logic and model interface
- `generate_data.py` - Creates synthetic training data 
- `train_model.py` - T5 model training pipeline
- `test_parser.py` - Examples and testing
