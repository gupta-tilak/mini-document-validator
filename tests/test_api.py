"""Tests for FastAPI endpoints."""

import os
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.models import ExtractedData, ValidationResult


# Mock environment variables before importing the app
os.environ["GEMINI_API_KEY"] = "test-api-key"

from main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_root_endpoint(self):
        """Test that root endpoint returns health status."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["status"] == "healthy"


class TestValidateEndpoint:
    """Test document validation endpoint."""

    @pytest.fixture
    def mock_extractor(self):
        """Mock AI extractor for testing."""
        with patch("main.ai_extractor") as mock:
            yield mock

    @pytest.fixture
    def mock_validator(self):
        """Mock validator for testing."""
        with patch("main.validator") as mock:
            yield mock

    def test_validate_success(self, mock_extractor, mock_validator):
        """Test successful validation with all rules passing."""
        # Mock AI extraction
        extracted_data = ExtractedData(
            policy_number="HM-2025-10-A4B",
            vessel_name="MV Neptune",
            policy_start_date="2025-11-01",
            policy_end_date="2026-10-31",
            insured_value=5000000,
        )
        mock_extractor.extract_data = AsyncMock(return_value=extracted_data)

        # Mock validation results
        validation_results = [
            ValidationResult(
                rule="Date Consistency",
                status="PASS",
                message="Policy end date is after start date.",
            ),
            ValidationResult(
                rule="Value Check",
                status="PASS",
                message="Insured value is valid.",
            ),
            ValidationResult(
                rule="Vessel Name Match",
                status="PASS",
                message="Vessel 'MV Neptune' is on the approved list.",
            ),
            ValidationResult(
                rule="Completeness Check",
                status="PASS",
                message="Policy number is present.",
            ),
        ]
        mock_validator.validate.return_value = validation_results

        # Make request
        response = client.post(
            "/validate",
            json={"document_text": "Sample insurance document text"},
        )

        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "extracted_data" in data
        assert "validation_results" in data

        # Verify extracted data
        assert data["extracted_data"]["policy_number"] == "HM-2025-10-A4B"
        assert data["extracted_data"]["vessel_name"] == "MV Neptune"
        assert data["extracted_data"]["insured_value"] == 5000000

        # Verify all validations passed
        assert len(data["validation_results"]) == 4
        assert all(r["status"] == "PASS" for r in data["validation_results"])

    def test_validate_failure(self, mock_extractor, mock_validator):
        """Test validation with all rules failing."""
        # Mock AI extraction
        extracted_data = ExtractedData(
            policy_number=None,
            vessel_name="The Wanderer",
            policy_start_date="2026-01-01",
            policy_end_date="2025-12-31",
            insured_value=-500,
        )
        mock_extractor.extract_data = AsyncMock(return_value=extracted_data)

        # Mock validation results
        validation_results = [
            ValidationResult(
                rule="Date Consistency",
                status="FAIL",
                message="Policy end date cannot be before the start date.",
            ),
            ValidationResult(
                rule="Value Check",
                status="FAIL",
                message="Insured value must be a positive number.",
            ),
            ValidationResult(
                rule="Vessel Name Match",
                status="FAIL",
                message="Vessel 'The Wanderer' is not on the approved list.",
            ),
            ValidationResult(
                rule="Completeness Check",
                status="FAIL",
                message="Policy number is missing.",
            ),
        ]
        mock_validator.validate.return_value = validation_results

        # Make request
        response = client.post(
            "/validate",
            json={"document_text": "Sample insurance document text"},
        )

        assert response.status_code == 200
        data = response.json()

        # Verify all validations failed
        assert len(data["validation_results"]) == 4
        assert all(r["status"] == "FAIL" for r in data["validation_results"])

    def test_validate_missing_document_text(self):
        """Test that missing document_text returns validation error."""
        response = client.post("/validate", json={})

        assert response.status_code == 422  # Validation error

    def test_validate_empty_document_text(self):
        """Test that empty document_text returns validation error."""
        response = client.post("/validate", json={"document_text": ""})

        assert response.status_code == 422  # Validation error

    def test_validate_extraction_error(self, mock_extractor, mock_validator):
        """Test handling of AI extraction errors."""
        # Mock AI extraction to raise an exception
        mock_extractor.extract_data = AsyncMock(
            side_effect=Exception("AI service unavailable")
        )

        # Make request
        response = client.post(
            "/validate",
            json={"document_text": "Sample document"},
        )

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data


class TestRequestValidation:
    """Test request model validation."""

    def test_valid_request(self):
        """Test that valid request is accepted."""
        response = client.post(
            "/validate",
            json={"document_text": "Valid document text"},
        )

        # Should not get validation error
        assert response.status_code != 422

    def test_invalid_request_type(self):
        """Test that invalid request type is rejected."""
        response = client.post(
            "/validate",
            json={"document_text": 12345},  # Should be string
        )

        assert response.status_code == 422
