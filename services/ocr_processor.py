"""
OCR Processor Service - Extracts text from images.
"""
import io
import base64
from PIL import Image
from typing import List, Optional, Dict
import pytesseract

from config import USE_TESSERACT, TESSERACT_PATH


class OCRProcessor:
    """Handles OCR text extraction from images."""
    
    def __init__(self):
        self.use_tesseract = USE_TESSERACT
        if self.use_tesseract and TESSERACT_PATH:
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
    
    def extract_text(self, image: Image.Image) -> str:
        """
        Extract text from a single image.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text string
        """
        if self.use_tesseract:
            return self._tesseract_extract(image)
        else:
            raise ValueError("No OCR backend configured")
    
    def extract_text_batch(self, images: List[Image.Image]) -> List[str]:
        """
        Extract text from multiple images.
        
        Args:
            images: List of PIL Image objects
            
        Returns:
            List of extracted text strings
        """
        return [self.extract_text(img) for img in images]
    
    def _tesseract_extract(self, image: Image.Image) -> str:
        """Extract text using Tesseract OCR."""
        try:
            # Preprocess image for better OCR
            processed = self._preprocess_image(image)
            
            # Configure Tesseract for better results
            custom_config = r'--oem 3 --psm 6 -l eng'
            
            text = pytesseract.image_to_string(processed, config=custom_config)
            return text.strip()
            
        except Exception as e:
            raise ValueError(f"Tesseract OCR failed: {str(e)}")
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR accuracy."""
        # Convert to grayscale
        if image.mode != 'L':
            gray = image.convert('L')
        else:
            gray = image.copy()
        
        # Increase size if too small
        width, height = gray.size
        if width < 1000:
            ratio = 1000 / width
            new_size = (int(width * ratio), int(height * ratio))
            gray = gray.resize(new_size, Image.Resampling.LANCZOS)
        
        return gray
    
    def image_to_base64(self, image: Image.Image, format: str = "PNG") -> str:
        """
        Convert PIL Image to base64 string for LLM vision APIs.
        
        Args:
            image: PIL Image object
            format: Image format (PNG, JPEG)
            
        Returns:
            Base64 encoded string
        """
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode('utf-8')
    
    def get_image_data_url(self, image: Image.Image, format: str = "PNG") -> str:
        """
        Get data URL for image (for LLM APIs).
        
        Args:
            image: PIL Image object
            format: Image format
            
        Returns:
            Data URL string
        """
        b64 = self.image_to_base64(image, format)
        mime_type = f"image/{format.lower()}"
        return f"data:{mime_type};base64,{b64}"
