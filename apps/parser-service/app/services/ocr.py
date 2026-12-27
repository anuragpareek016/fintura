import json
import logging
import os

import google.generativeai as genai
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

class InvoiceItemSchema(BaseModel):
    description: str = Field(description="Description of the item or service")
    quantity: float = Field(description="Quantity of the item")
    unit_price: float = Field(description="Unit price of the item")
    tax_rate: float = Field(description="Tax rate percentage (e.g. 18.0 for 18% GST)")
    tax_amount: float = Field(description="Tax amount for this item")
    total: float = Field(description="Total cost of the item including tax")

class InvoiceSchema(BaseModel):
    invoice_number: str | None = Field(description="Invoice number or unique identifier")
    invoice_date: str | None = Field(description="Invoice date in YYYY-MM-DD format")
    due_date: str | None = Field(description="Due date in YYYY-MM-DD format")
    vendor_name: str | None = Field(description="Name of the vendor/seller company")
    vendor_address: str | None = Field(description="Full billing address of the vendor")
    vendor_tax_id: str | None = Field(description="GSTIN/VAT/TIN or tax identifier of the vendor")
    customer_name: str | None = Field(description="Name of the customer/buyer")
    customer_address: str | None = Field(description="Full billing address of the customer")
    customer_tax_id: str | None = Field(description="GSTIN/VAT/TIN or tax identifier of the customer")
    subtotal: float | None = Field(description="Subtotal amount excluding tax")
    tax_amount: float | None = Field(description="Total tax amount on the invoice")
    discount: float | None = Field(description="Discount amount applied")
    total_amount: float | None = Field(description="Grand total amount of the invoice including taxes")
    currency: str = Field(description="Currency code (e.g. INR, USD, EUR)")
    items: list[InvoiceItemSchema] = Field(description="List of individual line items on the invoice")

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

