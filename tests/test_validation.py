"""Tests for validation logic."""

from datetime import datetime

import pytest

from app.models import ExtractedData, ValidationResult
from app.validation import DocumentValidator


@pytest.fixture
def validator():
    """Create a validator instance with test data."""
    # Use the actual valid vessels file
    return DocumentValidator("provided_assets/valid_vessels.json")


class TestDateConsistency:
    """Test date consistency validation rule."""

    def test_valid_dates(self, validator):
        """Test that valid date range passes validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_date_consistency(data)

        assert result.rule == "Date Consistency"
        assert result.status == "PASS"
        assert "after start date" in result.message

    def test_invalid_dates_reversed(self, validator):
        """Test that reversed dates fail validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-12-31",
            policy_end_date="2025-01-01",
            insured_value=1000000,
        )

        result = validator._validate_date_consistency(data)

        assert result.rule == "Date Consistency"
        assert result.status == "FAIL"
        assert "cannot be before" in result.message

    def test_missing_dates(self, validator):
        """Test that missing dates fail validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date=None,
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_date_consistency(data)

        assert result.rule == "Date Consistency"
        assert result.status == "FAIL"

    def test_invalid_date_format(self, validator):
        """Test that invalid date format fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="invalid-date",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_date_consistency(data)

        assert result.rule == "Date Consistency"
        assert result.status == "FAIL"


class TestInsuredValue:
    """Test insured value validation rule."""

    def test_positive_value(self, validator):
        """Test that positive value passes validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=5000000,
        )

        result = validator._validate_insured_value(data)

        assert result.rule == "Value Check"
        assert result.status == "PASS"
        assert "valid" in result.message

    def test_negative_value(self, validator):
        """Test that negative value fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=-500,
        )

        result = validator._validate_insured_value(data)

        assert result.rule == "Value Check"
        assert result.status == "FAIL"
        assert "positive" in result.message

    def test_zero_value(self, validator):
        """Test that zero value fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=0,
        )

        result = validator._validate_insured_value(data)

        assert result.rule == "Value Check"
        assert result.status == "FAIL"

    def test_missing_value(self, validator):
        """Test that missing value fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=None,
        )

        result = validator._validate_insured_value(data)

        assert result.rule == "Value Check"
        assert result.status == "FAIL"
        assert "missing" in result.message


class TestVesselNameMatch:
    """Test vessel name validation rule."""

    def test_valid_vessel(self, validator):
        """Test that approved vessel name passes validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_vessel_name(data)

        assert result.rule == "Vessel Name Match"
        assert result.status == "PASS"
        assert "approved list" in result.message

    def test_invalid_vessel(self, validator):
        """Test that non-approved vessel name fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="The Wanderer",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_vessel_name(data)

        assert result.rule == "Vessel Name Match"
        assert result.status == "FAIL"
        assert "not on the approved list" in result.message

    def test_missing_vessel(self, validator):
        """Test that missing vessel name fails validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name=None,
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_vessel_name(data)

        assert result.rule == "Vessel Name Match"
        assert result.status == "FAIL"
        assert "missing" in result.message


class TestCompleteness:
    """Test completeness validation rule."""

    def test_valid_policy_number(self, validator):
        """Test that present policy number passes validation."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_completeness(data)

        assert result.rule == "Completeness Check"
        assert result.status == "PASS"
        assert "present" in result.message

    def test_missing_policy_number(self, validator):
        """Test that missing policy number fails validation."""
        data = ExtractedData(
            policy_number=None,
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_completeness(data)

        assert result.rule == "Completeness Check"
        assert result.status == "FAIL"
        assert "missing" in result.message

    def test_empty_policy_number(self, validator):
        """Test that empty policy number fails validation."""
        data = ExtractedData(
            policy_number="   ",
            vessel_name="MV Neptune",
            policy_start_date="2025-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        result = validator._validate_completeness(data)

        assert result.rule == "Completeness Check"
        assert result.status == "FAIL"


class TestFullValidation:
    """Test complete validation workflow."""

    def test_all_pass(self, validator):
        """Test that valid data passes all validations."""
        data = ExtractedData(
            policy_number="HM-2025-10-A4B",
            vessel_name="MV Neptune",
            policy_start_date="2025-11-01",
            policy_end_date="2026-10-31",
            insured_value=5000000,
        )

        results = validator.validate(data)

        assert len(results) == 4
        assert all(r.status == "PASS" for r in results)

    def test_all_fail(self, validator):
        """Test that invalid data fails all validations."""
        data = ExtractedData(
            policy_number=None,
            vessel_name="The Wanderer",
            policy_start_date="2026-01-01",
            policy_end_date="2025-12-31",
            insured_value=-500,
        )

        results = validator.validate(data)

        assert len(results) == 4
        assert all(r.status == "FAIL" for r in results)

    def test_mixed_results(self, validator):
        """Test that partially valid data has mixed results."""
        data = ExtractedData(
            policy_number="TEST-001",
            vessel_name="MV Neptune",
            policy_start_date="2026-01-01",
            policy_end_date="2025-12-31",
            insured_value=1000000,
        )

        results = validator.validate(data)

        assert len(results) == 4
        # Should have at least one pass (vessel, value, completeness) and one fail (dates)
        passes = [r for r in results if r.status == "PASS"]
        fails = [r for r in results if r.status == "FAIL"]
        assert len(passes) > 0
        assert len(fails) > 0
