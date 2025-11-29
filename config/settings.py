"""
Application configuration settings.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
DEBUG_MODE = os.getenv("DEBUG_MODE", "false").lower() == "true"

# LLM Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", 4096))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", 0.1))

# OCR Configuration
USE_TESSERACT = os.getenv("USE_TESSERACT", "true").lower() == "true"
TESSERACT_PATH = os.getenv("TESSERACT_PATH", r"C:\Program Files\Tesseract-OCR\tesseract.exe")

# Azure Document Intelligence (optional - better accuracy)
AZURE_DOCUMENT_ENDPOINT = os.getenv("AZURE_DOCUMENT_ENDPOINT", "")
AZURE_DOCUMENT_KEY = os.getenv("AZURE_DOCUMENT_KEY", "")

# File Processing
TEMP_DIR = os.getenv("TEMP_DIR", "./temp")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", 50))
SUPPORTED_EXTENSIONS = [".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"]

# Page Types
PAGE_TYPES = ["Bill Detail", "Final Bill", "Pharmacy"]
