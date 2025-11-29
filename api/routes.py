"""
API Routes for bill extraction.
"""
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from models.schemas import (
    DocumentRequest, 
    SuccessResponse, 
    ErrorResponse,
    ExtractionData,
    TokenUsage
)
from services.document_loader import DocumentLoader
from services.llm_extractor import LLMExtractor


router = APIRouter()


@router.post("/extract-bill-data", response_model=SuccessResponse)
async def extract_bill_data(request: DocumentRequest):
    """
    Extract line items from medical bill document.
    
    Args:
        request: DocumentRequest with document URL
        
    Returns:
        SuccessResponse with extracted data and token usage
    """
    document_loader = DocumentLoader()
    llm_extractor = LLMExtractor()
    
    try:
        # Reset token usage for this request
        llm_extractor.reset_token_usage()
        
        # Load and convert document to images
        images, extension = await document_loader.load_document(request.document)
        
        if not images:
            raise ValueError("No pages found in document")
        
        # Extract data from all pages
        pagewise_items = await llm_extractor.extract_from_images(images)
        
        # Calculate total item count
        total_items = sum(len(page.bill_items) for page in pagewise_items)
        
        # Get token usage
        token_usage = llm_extractor.get_token_usage()
        
        # Build response
        response = SuccessResponse(
            is_success=True,
            token_usage=token_usage,
            data=ExtractionData(
                pagewise_line_items=pagewise_items,
                total_item_count=total_items
            )
        )
        
        return response
        
    except ValueError as e:
        # Client error
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponse(
                is_success=False,
                message=f"Failed to process document: {str(e)}"
            ).model_dump()
        )
        
    except Exception as e:
        # Server error
        print(f"Internal error: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                is_success=False,
                message="Failed to process document. Internal server error occurred"
            ).model_dump()
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "medical-bill-extractor"}
