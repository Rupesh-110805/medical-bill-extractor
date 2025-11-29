"""
Pydantic models for request/response schemas.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class DocumentRequest(BaseModel):
    """Request model for document extraction."""
    document: str = Field(..., description="URL to the document image/PDF")


class BillItem(BaseModel):
    """Individual bill line item."""
    item_name: str = Field(..., description="Item name exactly as in bill")
    item_amount: float = Field(..., description="Net amount post discounts")
    item_rate: float = Field(0.0, description="Rate per unit")
    item_quantity: float = Field(1.0, description="Quantity")


class PageLineItems(BaseModel):
    """Line items for a single page."""
    page_no: str = Field(..., description="Page number")
    page_type: str = Field(..., description="Bill Detail, Final Bill, or Pharmacy")
    bill_items: List[BillItem] = Field(default_factory=list)


class TokenUsage(BaseModel):
    """Token usage tracking for LLM calls."""
    total_tokens: int = 0
    input_tokens: int = 0
    output_tokens: int = 0


class ExtractionData(BaseModel):
    """Extracted data from document."""
    pagewise_line_items: List[PageLineItems] = Field(default_factory=list)
    total_item_count: int = 0


class SuccessResponse(BaseModel):
    """Successful extraction response."""
    is_success: bool = True
    token_usage: TokenUsage
    data: ExtractionData


class ErrorResponse(BaseModel):
    """Error response."""
    is_success: bool = False
    message: str = "Failed to process document"
