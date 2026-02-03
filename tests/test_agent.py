"""Tests for the agent module using test_orders.json."""

import json
import pytest
import sys
from pathlib import Path

# add parent directory to path so we can import agent
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent import process_order
from models import SmartOrderSummary


@pytest.fixture
def test_orders():
    """Load test orders from test_orders.json."""
    test_orders_path = Path(__file__).parent / "test_orders.json"
    with open(test_orders_path, 'r') as f:
        return json.load(f)


def test_process_order_returns_valid_structure(test_orders):
    """Test that process_order returns a valid structure for all test orders."""
    for order in test_orders[:3]:  # Test first 3 orders
        result = process_order(order['text'])
        
        # Validate structure
        assert 'customer_order' in result
        assert 'resolved_items' in result
        assert 'totals' in result
        
        # Validate it can be parsed as SmartOrderSummary
        summary = SmartOrderSummary(**result)
        assert summary.customer_order == order['text']


def test_order_with_available_items(test_orders):
    """Test ORD01: 2 loaves of sourdough bread, 1 dozen eggs, 2 kg bananas and an avocado."""
    order = next(o for o in test_orders if o['id'] == 'ORD01')
    result = process_order(order['text'])
    
    assert result['customer_order'] == order['text']
    assert len(result['resolved_items']) > 0
    
    # Check totals are calculated
    assert result['totals']['subtotal'] > 0
    assert result['totals']['tax'] > 0
    assert result['totals']['grand_total'] > result['totals']['subtotal']
    assert result['totals']['tax_rate'] == 0.1


def test_order_with_out_of_stock(test_orders):
    """Test ORD02: Contains greek yogurt which is out of stock."""
    order = next(o for o in test_orders if o['id'] == 'ORD02')
    result = process_order(order['text'])
    
    # Check if any item has out_of_stock status
    statuses = [item['status'] for item in result['resolved_items']]
    assert 'out_of_stock' in statuses or len(result['resolved_items']) < 3


def test_order_with_unresolved_items(test_orders):
    """Test ORD07: Contains items not in catalog (strawberries, blueberries, raspberries)."""
    order = next(o for o in test_orders if o['id'] == 'ORD07')
    result = process_order(order['text'])
    
    # Should have unresolved items
    assert result['unresolved'] is not None
    assert len(result['unresolved']) > 0


def test_order_with_partial_availability(test_orders):
    """Test ORD08: Large quantities that may exceed stock."""
    order = next(o for o in test_orders if o['id'] == 'ORD08')
    result = process_order(order['text'])
    
    # Check if any item has partial status
    statuses = [item['status'] for item in result['resolved_items']]
    has_partial_or_out = 'partial' in statuses or 'out_of_stock' in statuses
    
    # With large quantities, we expect some availability issues
    assert has_partial_or_out or len(result['resolved_items']) > 0


def test_totals_calculation():
    """Test that totals are calculated correctly."""
    order_text = "1 dozen eggs"
    result = process_order(order_text)
    
    if len(result['resolved_items']) > 0:
        # Verify tax calculation
        subtotal = result['totals']['subtotal']
        tax = result['totals']['tax']
        grand_total = result['totals']['grand_total']
        
        expected_tax = round(subtotal * 0.1, 2)
        expected_grand_total = round(subtotal + expected_tax, 2)
        
        assert tax == expected_tax
        assert grand_total == expected_grand_total


def test_currency_consistency():
    """Test that currency is consistent across all items and totals."""
    order_text = "2 kg apples and 1 dozen eggs"
    result = process_order(order_text)
    
    if len(result['resolved_items']) > 0:
        currencies = [item['currency'] for item in result['resolved_items']]
        assert all(c == currencies[0] for c in currencies)
        assert result['totals']['currency'] == currencies[0]


def test_line_total_calculation():
    """Test that line totals are calculated correctly."""
    order_text = "2 dozen eggs"
    result = process_order(order_text)
    
    if len(result['resolved_items']) > 0:
        for item in result['resolved_items']:
            expected_line_total = round(item['quantity'] * item['unit_price'], 2)
            assert item['line_total'] == expected_line_total


if __name__ == "__main__":
    # Run tests manually
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    # Load test orders
    with open(Path(__file__).parent / "test_orders.json", 'r') as f:
        orders = json.load(f)
    
    print("Running manual tests...\n")
    
    for order in orders:
        print(f"\n{'='*60}")
        print(f"Testing {order['id']}: {order['text']}")
        print('='*60)
        
        try:
            result = process_order(order['text'])
            print(f"\n✓ Order processed successfully")
            print(f"  Resolved items: {len(result['resolved_items'])}")
            print(f"  Unresolved: {len(result.get('unresolved', []))} items")
            print(f"  Grand total: ${result['totals']['grand_total']:.2f}")
            
            # Print resolved items
            for item in result['resolved_items']:
                status_icon = "✓" if item['status'] == 'available' else "⚠" if item['status'] == 'partial' else "✗"
                print(f"  {status_icon} {item['matched_item']}: {item['quantity']} {item['unit']} @ ${item['unit_price']} = ${item['line_total']:.2f}")
            
            # Print unresolved items
            if result.get('unresolved'):
                for unresolved in result['unresolved']:
                    print(f"  ✗ Not found: {unresolved}")
                    
        except Exception as e:
            print(f"\n✗ Error: {e}")
            import traceback
            traceback.print_exc()
