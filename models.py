from pydantic import BaseModel, Field
from typing import Optional, Literal


class ParsedItem(BaseModel):
    """Item parsed from natural language order"""
    name: str = Field(..., description="Item name extracted from order")
    quantity: float = Field(..., description="Quantity requested")
    unit: str = Field(..., description="Unit of measurement")


class ParsedOrder(BaseModel):
    """Parsed order response from LLM"""
    items: list[ParsedItem] = Field(..., description="List of parsed items")
    confidence: Optional[str] = Field(None, description="Confidence level of parsing")
    notes: Optional[str] = Field(None, description="Additional parsing notes")
    detected_language: Optional[str] = Field(None, description="Detected language code")


class ResolvedItem(BaseModel):
    """Item parsed from the order with matching and pricing details"""
    requested: str = Field(..., description="Raw parsed item phrase from customer order")
    matched_item: Optional[str] = Field(..., description="Catalog item name if matched, null if not found")
    item_id: Optional[str] = Field(None, description="Catalog item ID if matched")
    quantity: float = Field(..., description="Quantity normalized to the item's unit of measurement")
    unit: str = Field(..., description="Unit of measurement (kg, dozen, piece, bottle, etc.)")
    unit_price: float = Field(..., description="Price per unit")
    currency: str = Field(..., description="Currency code (e.g., USD)")
    status: Literal["available", "out_of_stock", "not_found", "partial"] = Field(
        ..., description="Availability status of the item"
    )
    notes: Optional[str] = Field(None, description="Additional notes about the item (e.g., only X available)")
    line_total: float = Field(..., description="Total price for this line item (quantity * unit_price)")


class Totals(BaseModel):
    """Order total calculations"""
    subtotal: float = Field(..., description="Sum of all line_total values")
    tax_rate: Optional[float] = Field(None, description="Applied tax rate (e.g., 0.1 for 10%)")
    tax: float = Field(..., description="Calculated tax amount")
    grand_total: float = Field(..., description="Final total including tax (subtotal + tax)")
    currency: str = Field(..., description="Currency code for all amounts")


class SmartOrderSummary(BaseModel):
    """Smart order summary with resolved items and totals"""
    customer_order: str = Field(..., description="Original free-text order from the customer")
    resolved_items: list[ResolvedItem] = Field(
        ..., description="List of items parsed from the order with matching and pricing details"
    )
    totals: Totals = Field(..., description="Order total calculations")
    unresolved: Optional[list[str]] = Field(
        None, description="List of phrases or items the agent could not map to catalog items"
    )
