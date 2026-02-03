"""
Grocery Store Agent Module

This module contains the main agent function that processes customer orders
and returns structured order summaries using LLM with tools.
"""

from typing import Dict, Any
from services.parser import OrderParser
from services.resolver2 import LLMOrderResolver

# Initialize services
parser = OrderParser()
resolver = LLMOrderResolver()


def process_order(customer_order: str) -> Dict[str, Any]:
    """
    Process a natural language grocery order and return a structured summary.
    
    This function uses an LLM-based approach:
    1. Parse the customer's free-text order to identify items and quantities
    2. Use LLM with tools (get_item, check_availability) to resolve items
    3. LLM calculates quantities, prices, and totals with structured output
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
    # parse the order
    parsed_order = parser.parse_order(customer_order)
    
    # resolve items using LLM with tools
    result = resolver.resolve_order(customer_order, parsed_order)
    
    return result.model_dump()
