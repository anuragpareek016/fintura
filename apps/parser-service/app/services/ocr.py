import os
import json
import logging
import google.generativeai as genai
from pydantic import BaseModel, Field
from typing import List, Optional

logger = logging.getLogger(__name__)

class InvoiceItemSchema(BaseModel):
    description: str = Field(description="Description of the item or service")
    quantity: float = Field(description="Quantity of the item")
    unit_price: float = Field(description="Unit price of the item")
    tax_rate: float = Field(description="Tax rate percentage (e.g. 18.0 for 18% GST)")
    tax_amount: float = Field(description="Tax amount for this item")
    total: float = Field(description="Total cost of the item including tax")

class InvoiceSchema(BaseModel):
    invoice_number: Optional[str] = Field(description="Invoice number or unique identifier")
    invoice_date: Optional[str] = Field(description="Invoice date in YYYY-MM-DD format")
    due_date: Optional[str] = Field(description="Due date in YYYY-MM-DD format")
    vendor_name: Optional[str] = Field(description="Name of the vendor/seller company")
    vendor_address: Optional[str] = Field(description="Full billing address of the vendor")
    vendor_tax_id: Optional[str] = Field(description="GSTIN/VAT/TIN or tax identifier of the vendor")
    customer_name: Optional[str] = Field(description="Name of the customer/buyer")
    customer_address: Optional[str] = Field(description="Full billing address of the customer")
    customer_tax_id: Optional[str] = Field(description="GSTIN/VAT/TIN or tax identifier of the customer")
    subtotal: Optional[float] = Field(description="Subtotal amount excluding tax")
    tax_amount: Optional[float] = Field(description="Total tax amount on the invoice")
    discount: Optional[float] = Field(description="Discount amount applied")
    total_amount: Optional[float] = Field(description="Grand total amount of the invoice including taxes")
    currency: str = Field(description="Currency code (e.g. INR, USD, EUR)")
    items: List[InvoiceItemSchema] = Field(description="List of individual line items on the invoice")

def extract_invoice_data(file_bytes: bytes, mime_type: str) -> dict:
    """
    Sends the invoice document to Gemini API to extract structured fields and line items.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY is not configured; invoice OCR cannot run.")
        raise RuntimeError("GEMINI_API_KEY is not configured; invoice OCR cannot run.")
        
    try:
        genai.configure(api_key=api_key)
        
        # Use gemini-1.5-flash since gemini-2.5-flash is not a standard model name
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = (
            "Extract all metadata and line items from this invoice. "
            "Convert dates to YYYY-MM-DD. Ensure totals match the sum of line items."
        )
        
        response = model.generate_content(
            [
                {
                    "mime_type": mime_type,
                    "data": file_bytes
                },
                prompt
            ],
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=InvoiceSchema
            )
        )
        
        return json.loads(response.text)
        
    except Exception as e:
        logger.exception("Gemini API invoice extraction failed")
        raise RuntimeError(f"Gemini API invoice extraction failed: {e}") from e

