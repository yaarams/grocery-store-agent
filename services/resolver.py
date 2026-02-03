"""Order resolution service for matching items and calculating totals."""

from typing import Dict, Any, Optional, Tuple
from models import ParsedItem, ResolvedItem, Totals
from tools import get_item, check_availability


class OrderResolver:
    """Service for resolving parsed items to catalog items and calculating totals."""
    
    def __init__(self, tax_rate: float = 0.1):
        """
        Initialize the order resolver.
        
        Args:
            tax_rate: Tax rate to apply (default 0.1 for 10%)
        """
        self.tax_rate = tax_rate
    
    def resolve_item_availability(
        self,
        parsed_item: ParsedItem,
        catalog_item: Dict[str, Any]
    ) -> Tuple[str, float, Optional[str]]:
        """
        Check availability and determine status, actual quantity, and notes.
        
        Args:
            parsed_item: Parsed item from customer order
            catalog_item: Matched catalog item
            
        Returns:
            Tuple of (status, actual_quantity, notes)
        """
        availability = check_availability(catalog_item["id"], parsed_item.quantity)
        
        if availability["status"] == "out_of_stock":
            return "out_of_stock", 0, "Out of stock"
        elif availability["status"] == "partial":
            actual_qty = availability["can_fulfill"]
            notes = f"Only {actual_qty} {parsed_item.unit} available"
            return "partial", actual_qty, notes
        else:
            return "available", parsed_item.quantity, None
    
    def create_resolved_item(
        self,
        parsed_item: ParsedItem,
        catalog_item: Dict[str, Any]
    ) -> ResolvedItem:
        """
        Create a ResolvedItem from parsed item and catalog match.
        
        Args:
            parsed_item: Parsed item from customer order
            catalog_item: Matched catalog item
            
        Returns:
            ResolvedItem with pricing and availability information
        """
        status, actual_qty, notes = self.resolve_item_availability(parsed_item, catalog_item)
        
        line_total = round(actual_qty * catalog_item["unit_price"], 2)
        
        return ResolvedItem(
            requested=f"{parsed_item.quantity} {parsed_item.unit} {parsed_item.name}",
            matched_item=catalog_item["name"],
            item_id=catalog_item["id"],
            quantity=actual_qty,
            unit=catalog_item["unit"],
            unit_price=catalog_item["unit_price"],
            currency=catalog_item["currency"],
            status=status,
            notes=notes,
            line_total=line_total
        )
    
    def calculate_totals(self, resolved_items: list[ResolvedItem], currency: str = "USD") -> Totals:
        """
        Calculate order totals with tax.
        
        Args:
            resolved_items: List of resolved items
            currency: Currency code for totals
            
        Returns:
            Totals with subtotal, tax, and grand total
        """
        subtotal = round(sum(item.line_total for item in resolved_items), 2)
        tax = round(subtotal * self.tax_rate, 2)
        grand_total = round(subtotal + tax, 2)
        
        return Totals(
            subtotal=subtotal,
            tax_rate=self.tax_rate,
            tax=tax,
            grand_total=grand_total,
            currency=currency
        )
