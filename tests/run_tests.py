"""Simple test runner for the grocery store agent."""

import json
import sys
from pathlib import Path
from dotenv import load_dotenv

# add parent directory to path so we can import agent and models
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent import process_order #TODO can use agent, agent2

# Load environment variables
load_dotenv()


def run_all_tests():
    """Run tests with all orders from test_orders.json."""
    test_orders_path = Path(__file__).parent / "test_orders.json"
    
    with open(test_orders_path, 'r') as f:
        orders = json.load(f)
    
    print("=" * 80)
    print("GROCERY STORE AGENT - TEST SUITE")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for order in orders:
        print(f"\n{'='*80}")
        print(f"Test: {order['id']}")
        print(f"Order: {order['text']}")
        print('='*80)
        
        try:
            result = process_order(order['text'])
            
            print(f"\n✓ Order processed successfully")
            print(f"\nResolved Items: {len(result['resolved_items'])}")
            
            for item in result['resolved_items']:
                status_icon = {
                    'available': '✓',
                    'partial': '⚠',
                    'out_of_stock': '✗',
                    'not_found': '?'
                }.get(item['status'], '?')
                
                print(f"  {status_icon} {item['matched_item']}")
                print(f"     Requested: {item['requested']}")
                print(f"     Quantity: {item['quantity']} {item['unit']} @ ${item['unit_price']:.2f}")
                print(f"     Status: {item['status']}")
                if item.get('notes'):
                    print(f"     Notes: {item['notes']}")
                print(f"     Line Total: ${item['line_total']:.2f}")
            
            if result.get('unresolved'):
                print(f"\nUnresolved Items: {len(result['unresolved'])}")
                for unresolved in result['unresolved']:
                    print(f"  ✗ {unresolved}")
            
            print(f"\nTotals:")
            print(f"  Subtotal: ${result['totals']['subtotal']:.2f}")
            print(f"  Tax (10%): ${result['totals']['tax']:.2f}")
            print(f"  Grand Total: ${result['totals']['grand_total']:.2f} {result['totals']['currency']}")
            
            passed += 1
            
        except Exception as e:
            print(f"\n✗ Error processing order: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print(f"\n{'='*80}")
    print(f"TEST SUMMARY")
    print('='*80)
    print(f"Total: {len(orders)} | Passed: {passed} | Failed: {failed}")
    print('='*80)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
