"""
Grocery Store Agent Module

This module contains the main agent function that processes customer orders
and returns structured order summaries.
"""

from typing import Dict, Any
from models import SmartOrderSummary, ResolvedItem
from services import OrderParser, OrderResolver
from tools import get_item

# Initialize services
parser = OrderParser()
resolver = OrderResolver(tax_rate=0.1)


def process_order(customer_order: str) -> Dict[str, Any]:
    """
    Process a natural language grocery order and return a structured summary.
    
    This function should:
    1. Parse the customer's free-text order to identify items and quantities
    2. Use the available tools (get_stock, get_item) to match items with the catalog
    3. Calculate quantities, prices, and totals
    4. Handle cases where items are out of stock, not found, or partially available
    5. Return a structured response matching the output_schema.json format
    
    Args:
        customer_order (str): Free-text order from the customer
            Example: "I want to buy 1kg of apples, 1 bag of juice"
    
    Returns:
        Dict[str, Any]: Structured order summary matching output_schema.json
            Contains:
            - customer_order: original order text
            - resolved_items: list of matched items with pricing
            - totals: subtotal, tax, and grand total
            - unresolved: list of items that couldn't be matched
    
    Example:
        >>> order = "2 dozen eggs and 1kg of apples"
        >>> result = process_order(order)
        >>> print(result['totals']['grand_total'])
    """
    # Parse the order using OrderParser service
    parsed = parser.parse_order(customer_order)
    print(parsed)
    
    resolved_items: list[ResolvedItem] = []
    unresolved: list[str] = []
    
    # Process each parsed item
    for parsed_item in parsed.items:
        # Match item to catalog
        catalog_item = get_item(parsed_item.name)
        
        if not catalog_item:
            unresolved.append(f"{parsed_item.quantity} {parsed_item.unit} {parsed_item.name}")
            continue
        
        # Create resolved item using OrderResolver service
        resolved_item = resolver.create_resolved_item(parsed_item, catalog_item)
        resolved_items.append(resolved_item)
    
    # Determine currency from resolved items
    currency = resolved_items[0].currency if resolved_items else "USD"
    
    # Calculate totals using OrderResolver service
    totals = resolver.calculate_totals(resolved_items, currency)
    
    # Create final result
    result = SmartOrderSummary(
        customer_order=customer_order,
        resolved_items=resolved_items,
        totals=totals,
        unresolved=unresolved if unresolved else None
    )
    
    return result.model_dump()
