"""
Document Loader Service - Downloads and processes documents from URLs.
"""
import os
import io
import httpx
import fitz  # PyMuPDF
from PIL import Image
from typing import List, Tuple, Optional
from pathlib import Path

from config import TEMP_DIR, SUPPORTED_EXTENSIONS, MAX_FILE_SIZE_MB
from utils.helpers import is_valid_url, get_file_extension, generate_temp_filename, ensure_directory


class DocumentLoader:
    """Handles document downloading and conversion."""
    
    def __init__(self):
        self.temp_dir = TEMP_DIR
        ensure_directory(self.temp_dir)
    
    async def load_document(self, url: str) -> Tuple[List[Image.Image], str]:
        """
        Download document from URL and convert to list of PIL Images.
        
        Args:
            url: URL to the document
            
        Returns:
            Tuple of (list of PIL Images for each page, file extension)
        """
        if not is_valid_url(url):
            raise ValueError(f"Invalid URL: {url}")
        
        # Download the document
        content, content_type = await self._download_document(url)
        
        # Determine file type
        extension = self._determine_extension(url, content_type)
        
        # Convert to images
        if extension == '.pdf':
            images = self._pdf_to_images(content)
        else:
            images = [self._bytes_to_image(content)]
        
        return images, extension
    
    async def _download_document(self, url: str) -> Tuple[bytes, str]:
        """Download document from URL."""
        async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            content_type = response.headers.get('content-type', '')
            content = response.content
            
            # Check file size
            size_mb = len(content) / (1024 * 1024)
            if size_mb > MAX_FILE_SIZE_MB:
                raise ValueError(f"File too large: {size_mb:.2f}MB > {MAX_FILE_SIZE_MB}MB")
            
            return content, content_type
    
    def _determine_extension(self, url: str, content_type: str) -> str:
        """Determine file extension from URL or content type."""
        # Try from URL first
        ext = get_file_extension(url)
        if ext in SUPPORTED_EXTENSIONS:
            return ext
        
        # Try from content type
        content_type_map = {
            'application/pdf': '.pdf',
            'image/png': '.png',
            'image/jpeg': '.jpg',
            'image/jpg': '.jpg',
            'image/tiff': '.tiff',
            'image/bmp': '.bmp',
        }
        
        for ct, extension in content_type_map.items():
            if ct in content_type.lower():
                return extension
        
        return '.png'  # Default
    
    def _pdf_to_images(self, pdf_content: bytes, dpi: int = 200) -> List[Image.Image]:
        """Convert PDF bytes to list of PIL Images using PyMuPDF."""
        images = []
        
        try:
            # Open PDF from bytes
            pdf_document = fitz.open(stream=pdf_content, filetype="pdf")
            
            for page_num in range(len(pdf_document)):
                page = pdf_document.load_page(page_num)
                
                # Render page to image
                # zoom = dpi / 72  # 72 is the default PDF DPI
                zoom = 2.0  # 2x zoom for better quality
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                
                # Convert to PIL Image
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                images.append(img)
            
            pdf_document.close()
            
        except Exception as e:
            raise ValueError(f"Failed to process PDF: {str(e)}")
        
        if not images:
            raise ValueError("No pages found in PDF")
        
        return images
    
    def _bytes_to_image(self, content: bytes) -> Image.Image:
        """Convert image bytes to PIL Image."""
        try:
            image = Image.open(io.BytesIO(content))
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            return image
        except Exception as e:
            raise ValueError(f"Failed to process image: {str(e)}")
    
    def save_temp_image(self, image: Image.Image, filename: str) -> str:
        """Save image to temp directory and return path."""
        filepath = os.path.join(self.temp_dir, filename)
        image.save(filepath, 'PNG')
        return filepath
    
    def cleanup_temp_files(self, pattern: str = None) -> None:
        """Clean up temporary files."""
        try:
            for file in Path(self.temp_dir).glob(pattern or '*'):
                if file.is_file():
                    file.unlink()
        except Exception:
            pass  # Ignore cleanup errors
