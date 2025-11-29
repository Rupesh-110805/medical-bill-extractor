# Medical Bill Extractor API

An AI-powered API for extracting line items from medical bills and invoices. Built for the BFHL Datathon.

## 🎯 Problem Statement

Extract line item details from medical bills (multi-page PDFs/images) and provide:
- Individual line item amounts
- Sub-totals (where they exist)
- Final totals

## 🏗️ Architecture

```
├── api/
│   ├── __init__.py
│   └── routes.py          # FastAPI routes
├── config/
│   ├── __init__.py
│   └── settings.py        # Configuration settings
├── models/
│   ├── __init__.py
│   └── schemas.py         # Pydantic models
├── services/
│   ├── __init__.py
│   ├── document_loader.py # Document download & PDF to image
│   ├── ocr_processor.py   # OCR text extraction
│   └── llm_extractor.py   # LLM-based data extraction
├── utils/
│   ├── __init__.py
│   └── helpers.py         # Utility functions
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
└── .env.example          # Environment template
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- OpenAI API Key
- Tesseract OCR (optional, for fallback)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd medical-receipt-analyzer
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   .\venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

5. **Install Tesseract OCR (optional)**
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - Linux: `sudo apt-get install tesseract-ocr`
   - Mac: `brew install tesseract`

### Running the Server

```bash
# Development
python main.py

# Or with uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Server will be available at `http://localhost:8000`

## 📡 API Endpoints

### Extract Bill Data

**POST** `/extract-bill-data`

**Request:**
```json
{
    "document": "https://example.com/bill.pdf"
}
```

**Response (Success):**
```json
{
    "is_success": true,
    "token_usage": {
        "total_tokens": 1523,
        "input_tokens": 1245,
        "output_tokens": 278
    },
    "data": {
        "pagewise_line_items": [
            {
                "page_no": "1",
                "page_type": "Pharmacy",
                "bill_items": [
                    {
                        "item_name": "Livi 300mg Tab",
                        "item_amount": 448.0,
                        "item_rate": 32.0,
                        "item_quantity": 14.0
                    }
                ]
            }
        ],
        "total_item_count": 1
    }
}
```

**Response (Error):**
```json
{
    "is_success": false,
    "message": "Failed to process document. Error details..."
}
```

### Health Check

**GET** `/health`

```json
{
    "status": "healthy",
    "service": "medical-bill-extractor"
}
```

## 📝 API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `API_HOST` | 0.0.0.0 | Server host |
| `API_PORT` | 8000 | Server port |
| `DEBUG_MODE` | false | Enable debug mode |
| `OPENAI_API_KEY` | - | OpenAI API key (required) |
| `LLM_MODEL` | gpt-4o | LLM model to use |
| `LLM_MAX_TOKENS` | 4096 | Max tokens per request |
| `USE_TESSERACT` | true | Use Tesseract OCR fallback |

## 📊 Page Types

The API classifies pages into three types:
- **Bill Detail**: Detailed itemized charges
- **Final Bill**: Summary/final bill page
- **Pharmacy**: Medication/pharmacy bills

## 🛠️ Technical Details

### Document Processing Pipeline

1. **Document Loading**: Download document from URL, handle PDFs and images
2. **PDF Conversion**: Convert multi-page PDFs to individual images using PyMuPDF
3. **Extraction**: Use GPT-4 Vision to extract line items directly from images
4. **Fallback**: If vision fails, use Tesseract OCR + GPT-4 text

### Token Tracking

The API tracks all LLM token usage:
- `input_tokens`: Tokens in prompts
- `output_tokens`: Tokens in responses
- `total_tokens`: Sum of input + output

## 🚀 Deployment

### Render.com

1. Connect your GitHub repository
2. Set environment variables in Render dashboard
3. Deploy with:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### Railway

1. Connect GitHub repository
2. Add environment variables
3. Railway auto-detects Python and deploys

### Docker (Optional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📋 Testing

Test with the provided sample documents:
```bash
curl -X POST "http://localhost:8000/extract-bill-data" \
  -H "Content-Type: application/json" \
  -d '{"document": "YOUR_DOCUMENT_URL"}'
```

## 🏆 Evaluation Criteria

1. **Accuracy of line item data extraction**
2. **Accuracy of bill totals extraction**
3. **No missed entries**
4. **No double counting**

## 📄 License

MIT License

## 👤 Author

Built for BFHL Datathon 2025
