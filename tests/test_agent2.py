"""Quick test for agent2 with LLM-based resolution."""

import sys
from pathlib import Path

# add parent directory to path so we can import agent2
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent2 import process_order

# Simple test
order_text = "I want 2 dozen eggs and 1 kg of apples"
print(f"Testing order: {order_text}\n")

try:
    result = process_order(order_text)
    print("✓ Order processed successfully!")
    print(f"\nResolved items: {len(result['resolved_items'])}")
    print(f"Grand total: ${result['totals']['grand_total']:.2f}")
    
    for item in result['resolved_items']:
        print(f"  - {item['matched_item']}: {item['quantity']} {item['unit']} @ ${item['unit_price']} = ${item['line_total']:.2f}")
    
    if result.get('unresolved'):
        print(f"\nUnresolved items: {result['unresolved']}")
        
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
