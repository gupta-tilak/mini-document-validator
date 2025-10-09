"""FastAPI application for insurance document validation."""

import logging
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse

from app.ai_extractor import AIExtractor
from app.config import get_settings
from app.models import DocumentRequest, DocumentValidationResponse
from app.validation import DocumentValidator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Global instances (for local development with lifespan)
ai_extractor: AIExtractor = None
validator: DocumentValidator = None


@lru_cache()
def get_ai_extractor() -> AIExtractor:
    """Get or create AI extractor instance (cached for Vercel compatibility)."""
    settings = get_settings()
    return AIExtractor(settings)


@lru_cache()
def get_validator() -> DocumentValidator:
    """Get or create validator instance (cached for Vercel compatibility)."""
    settings = get_settings()
    return DocumentValidator(settings.valid_vessels_path)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for FastAPI application.
    Initializes services on startup and cleans up on shutdown.
    Note: This works for local development but not on Vercel serverless.
    """
    global ai_extractor, validator

    # Startup: Initialize services
    settings = get_settings()
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    ai_extractor = AIExtractor(settings)
    validator = DocumentValidator(settings.valid_vessels_path)

    logger.info("Application initialized successfully")
    yield

    # Shutdown: Cleanup (if needed)
    logger.info("Application shutdown")


# Create FastAPI application
app = FastAPI(
    title="Insurance Document Validator",
    description="AI-powered microservice for validating insurance documents",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint for health check."""
    settings = get_settings()
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "status": "healthy",
    }


@app.post(
    "/validate",
    response_model=DocumentValidationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Validation"],
    summary="Validate insurance document",
    description="Extract structured data from document text and run validation rules",
)
async def validate_document(request: DocumentRequest) -> DocumentValidationResponse:
    """
    Validate an insurance document.

    This endpoint:
    1. Extracts structured data from raw document text using AI
    2. Runs business validation rules against the extracted data
    3. Returns both the extracted data and validation results

    Args:
        request: DocumentRequest containing the raw document text

    Returns:
        DocumentValidationResponse with extracted data and validation results

    Raises:
        HTTPException: If AI extraction fails or other errors occur
    """
    try:
        logger.info("Processing document validation request")

        # Get service instances (works on both local and Vercel)
        extractor = ai_extractor if ai_extractor is not None else get_ai_extractor()
        val = validator if validator is not None else get_validator()

        # Step 1: Extract data using AI
        extracted_data = await extractor.extract_data(request.document_text)
        logger.info(f"Extracted data: {extracted_data.model_dump()}")

        # Step 2: Run validation rules
        validation_results = val.validate(extracted_data)
        logger.info(f"Validation complete: {len(validation_results)} rules checked")

        # Step 3: Build and return response
        response = DocumentValidationResponse(
            extracted_data=extracted_data,
            validation_results=validation_results,
        )

        return response

    except Exception as e:
        logger.error(f"Validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Document validation failed: {str(e)}",
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal error occurred. Please try again later."},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )

