"""Pydantic models for request/response validation."""

from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class DocumentRequest(BaseModel):
    """Request model for document validation."""

    document_text: str = Field(
        ...,
        description="Raw text content of the insurance document to validate",
        min_length=1,
    )


class ExtractedData(BaseModel):
    """Model for AI-extracted insurance document data."""

    policy_number: Optional[str] = Field(None, description="Policy reference number")
    vessel_name: Optional[str] = Field(None, description="Name of the insured vessel")
    policy_start_date: Optional[str] = Field(
        None, description="Policy start date in YYYY-MM-DD format"
    )
    policy_end_date: Optional[str] = Field(
        None, description="Policy end date in YYYY-MM-DD format"
    )
    insured_value: Optional[float] = Field(None, description="Total insured value in USD")


class ValidationResult(BaseModel):
    """Model for individual validation rule result."""

    rule: str = Field(..., description="Name of the validation rule")
    status: Literal["PASS", "FAIL"] = Field(..., description="Validation status")
    message: str = Field(..., description="Descriptive message about the validation result")


class DocumentValidationResponse(BaseModel):
    """Response model for document validation."""

    extracted_data: ExtractedData = Field(..., description="AI-extracted structured data")
    validation_results: List[ValidationResult] = Field(
        ..., description="Results of all validation checks"
    )
