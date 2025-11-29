"""
LLM Extractor Service - Extracts structured data from documents using LLM.
"""
import json
import re
from typing import List, Dict, Any, Tuple, Optional
from PIL import Image
from openai import OpenAI

from config import OPENAI_API_KEY, LLM_MODEL, LLM_MAX_TOKENS, LLM_TEMPERATURE, PAGE_TYPES
from models.schemas import BillItem, PageLineItems, TokenUsage
from services.ocr_processor import OCRProcessor


class LLMExtractor:
    """Extracts structured bill data using LLM."""
    
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = LLM_MODEL
        self.ocr_processor = OCRProcessor()
        self.total_tokens = TokenUsage()
    
    def reset_token_usage(self):
        """Reset token usage counters."""
        self.total_tokens = TokenUsage()
    
    def get_token_usage(self) -> TokenUsage:
        """Get accumulated token usage."""
        return self.total_tokens
    
    def _update_token_usage(self, usage):
        """Update token usage from API response."""
        if usage:
            self.total_tokens.input_tokens += getattr(usage, 'prompt_tokens', 0)
            self.total_tokens.output_tokens += getattr(usage, 'completion_tokens', 0)
            self.total_tokens.total_tokens += getattr(usage, 'total_tokens', 0)
    
    async def extract_from_images(self, images: List[Image.Image]) -> List[PageLineItems]:
        """
        Extract bill data from list of page images.
        
        Args:
            images: List of PIL Image objects (one per page)
            
        Returns:
            List of PageLineItems for each page
        """
        all_page_items = []
        
        for page_num, image in enumerate(images, start=1):
            page_items = await self._extract_single_page(image, page_num)
            if page_items.bill_items:  # Only add if there are items
                all_page_items.append(page_items)
        
        return all_page_items
    
    async def _extract_single_page(self, image: Image.Image, page_num: int) -> PageLineItems:
        """Extract bill items from a single page image."""
        
        # Use vision model if available
        if 'vision' in self.model.lower() or 'gpt-4o' in self.model.lower() or 'gpt-4-turbo' in self.model.lower():
            return await self._extract_with_vision(image, page_num)
        else:
            # Fall back to OCR + text model
            return await self._extract_with_ocr(image, page_num)
    
    async def _extract_with_vision(self, image: Image.Image, page_num: int) -> PageLineItems:
        """Extract using GPT-4 Vision."""
        
        # Convert image to base64
        image_data_url = self.ocr_processor.get_image_data_url(image)
        
        prompt = self._get_extraction_prompt()
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting structured data from medical bills and invoices. Extract line items accurately without missing any entries or double-counting."
                    },
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_data_url,
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=LLM_MAX_TOKENS,
                temperature=LLM_TEMPERATURE,
                response_format={"type": "json_object"}
            )
            
            self._update_token_usage(response.usage)
            
            return self._parse_response(response.choices[0].message.content, page_num)
            
        except Exception as e:
            print(f"Vision extraction failed for page {page_num}: {str(e)}")
            # Fall back to OCR
            return await self._extract_with_ocr(image, page_num)
    
    async def _extract_with_ocr(self, image: Image.Image, page_num: int) -> PageLineItems:
        """Extract using OCR + text model."""
        
        # Get OCR text
        ocr_text = self.ocr_processor.extract_text(image)
        
        if not ocr_text.strip():
            return PageLineItems(page_no=str(page_num), page_type="Bill Detail", bill_items=[])
        
        prompt = self._get_extraction_prompt_with_text(ocr_text)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert at extracting structured data from medical bills and invoices. Extract line items accurately from the OCR text provided."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=LLM_MAX_TOKENS,
                temperature=LLM_TEMPERATURE,
                response_format={"type": "json_object"}
            )
            
            self._update_token_usage(response.usage)
            
            return self._parse_response(response.choices[0].message.content, page_num)
            
        except Exception as e:
            print(f"OCR extraction failed for page {page_num}: {str(e)}")
            return PageLineItems(page_no=str(page_num), page_type="Bill Detail", bill_items=[])
    
    def _get_extraction_prompt(self) -> str:
        """Get the prompt for vision-based extraction."""
        return """Analyze this medical bill/invoice image and extract ALL line items.

For each line item, extract:
- item_name: The exact name as shown in the bill
- item_amount: The net amount (total after any discounts) as a number
- item_rate: The rate per unit (or same as amount if not shown)
- item_quantity: The quantity (default to 1 if not shown)

Also determine the page_type from: "Bill Detail", "Final Bill", "Pharmacy"

IMPORTANT RULES:
1. Extract EVERY line item - don't miss any entries
2. Do NOT count sub-totals or grand totals as line items
3. Do NOT double count items that appear in summaries
4. Use the EXACT item names from the bill
5. For amounts, use the net/final amount after discounts

Return JSON in this exact format:
{
    "page_type": "Bill Detail" or "Final Bill" or "Pharmacy",
    "bill_items": [
        {
            "item_name": "exact name from bill",
            "item_amount": 123.45,
            "item_rate": 12.34,
            "item_quantity": 10
        }
    ]
}

If this page has no line items (e.g., it's a cover page), return:
{"page_type": "Bill Detail", "bill_items": []}"""

    def _get_extraction_prompt_with_text(self, ocr_text: str) -> str:
        """Get the prompt for OCR text-based extraction."""
        return f"""Analyze this medical bill/invoice text (from OCR) and extract ALL line items.

OCR TEXT:
{ocr_text}

For each line item, extract:
- item_name: The exact name as shown in the bill
- item_amount: The net amount (total after any discounts) as a number
- item_rate: The rate per unit (or same as amount if not shown)
- item_quantity: The quantity (default to 1 if not shown)

Also determine the page_type from: "Bill Detail", "Final Bill", "Pharmacy"

IMPORTANT RULES:
1. Extract EVERY line item - don't miss any entries
2. Do NOT count sub-totals or grand totals as line items
3. Do NOT double count items
4. Use the EXACT item names from the bill
5. For amounts, use the net/final amount after discounts

Return JSON in this exact format:
{{
    "page_type": "Bill Detail" or "Final Bill" or "Pharmacy",
    "bill_items": [
        {{
            "item_name": "exact name from bill",
            "item_amount": 123.45,
            "item_rate": 12.34,
            "item_quantity": 10
        }}
    ]
}}

If this page has no line items, return:
{{"page_type": "Bill Detail", "bill_items": []}}"""

    def _parse_response(self, response_text: str, page_num: int) -> PageLineItems:
        """Parse LLM response into PageLineItems."""
        try:
            # Try to parse JSON
            data = json.loads(response_text)
            
            # Extract page type
            page_type = data.get("page_type", "Bill Detail")
            if page_type not in PAGE_TYPES:
                page_type = "Bill Detail"
            
            # Extract bill items
            bill_items = []
            for item in data.get("bill_items", []):
                try:
                    bill_item = BillItem(
                        item_name=str(item.get("item_name", "Unknown")),
                        item_amount=float(item.get("item_amount", 0)),
                        item_rate=float(item.get("item_rate", item.get("item_amount", 0))),
                        item_quantity=float(item.get("item_quantity", 1))
                    )
                    bill_items.append(bill_item)
                except Exception as e:
                    print(f"Failed to parse item: {item}, error: {e}")
                    continue
            
            return PageLineItems(
                page_no=str(page_num),
                page_type=page_type,
                bill_items=bill_items
            )
            
        except json.JSONDecodeError as e:
            print(f"JSON parse error for page {page_num}: {e}")
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                return self._parse_response(json_match.group(), page_num)
            return PageLineItems(page_no=str(page_num), page_type="Bill Detail", bill_items=[])
