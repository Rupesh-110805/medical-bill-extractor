"""
Utility helper functions.
"""
import os
import re
import hashlib
from typing import Optional
from urllib.parse import urlparse


def is_valid_url(url: str) -> bool:
    """Check if string is a valid URL."""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def get_file_extension(url: str) -> str:
    """Extract file extension from URL."""
    parsed = urlparse(url)
    path = parsed.path.lower()
    
    for ext in ['.pdf', '.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
        if ext in path:
            return ext
    
    # Default to image if can't determine
    return '.png'


def generate_temp_filename(url: str, extension: str) -> str:
    """Generate unique temp filename from URL hash."""
    url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
    return f"doc_{url_hash}{extension}"


def ensure_directory(dir_path: str) -> None:
    """Create directory if it doesn't exist."""
    os.makedirs(dir_path, exist_ok=True)


def clean_text(text: str) -> str:
    """Clean extracted text."""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters that might interfere
    text = text.replace('\x00', '')
    return text.strip()


def parse_amount(amount_str: str) -> float:
    """Parse amount string to float."""
    try:
        # Remove currency symbols and commas
        cleaned = re.sub(r'[₹$,\s]', '', str(amount_str))
        # Handle parentheses for negative numbers
        if cleaned.startswith('(') and cleaned.endswith(')'):
            cleaned = '-' + cleaned[1:-1]
        return float(cleaned)
    except (ValueError, TypeError):
        return 0.0


def parse_quantity(qty_str: str) -> float:
    """Parse quantity string to float."""
    try:
        cleaned = re.sub(r'[^\d.]', '', str(qty_str))
        return float(cleaned) if cleaned else 1.0
    except (ValueError, TypeError):
        return 1.0
