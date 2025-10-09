"""Integration tests for AI extraction (requires API key)."""

import pytest

from app.ai_extractor import AIExtractor
from app.config import Settings

# Mark all tests in this module as integration tests (skip by default)
pytestmark = pytest.mark.skipif(
    True,  # Change to False when you have a valid GEMINI_API_KEY in .env
    reason="Integration tests require valid GEMINI_API_KEY"
)


@pytest.fixture
def ai_extractor():
    """Create AI extractor with real settings."""
    try:
        settings = Settings()
        return AIExtractor(settings)
    except Exception as e:
        pytest.skip(f"Cannot initialize AI extractor: {e}")


@pytest.mark.asyncio
class TestAIExtractorIntegration:
    """Integration tests for AI extraction (requires valid API key)."""

    async def test_extract_from_pass_document(self, ai_extractor):
        """Test extraction from a document that should pass validation."""
        document_text = """
        *** OFFICIAL COVER NOTE - GLOBAL MARINE ASSURANCE ***
        
        This document confirms the marine insurance policy details for the vessel specified below.
        
        The policy, identified by reference number HM-2025-10-A4B, has been issued for the vessel named 'MV Neptune'.
        
        Coverage Period:
        - Policy Effective Date: November 1st, 2025
        - Policy Expiration Date: October 31st, 2026
        
        Financials:
        - Total Insured Value: $5,000,000 USD
        """

        result = await ai_extractor.extract_data(document_text)

        # Verify extraction
        assert result.policy_number == "HM-2025-10-A4B"
        assert result.vessel_name == "MV Neptune"
        assert result.policy_start_date == "2025-11-01"
        assert result.policy_end_date == "2026-10-31"
        assert result.insured_value == 5000000

    async def test_extract_from_fail_document(self, ai_extractor):
        """Test extraction from a document that should fail validation."""
        document_text = """
        TO: Underwriting Team
        FROM: Junior Analyst
        SUBJECT: URGENT CORRECTION - Policy for 'The Wanderer'
        
        Please see the notes below for the vessel 'The Wanderer'. 
        The policy ID is still pending from the broker, so that field is blank for now.
        
        The client initially requested coverage from Jan 1, 2026, 
        but the actual policy term is set to expire on Dec 31, 2025.
        
        There was a data entry error on the value. It should be recorded as 
        a debit of 500 dollars. Please mark the insured value as -500 for now.
        """

        result = await ai_extractor.extract_data(document_text)

        # Verify extraction
        assert result.policy_number is None or result.policy_number == ""
        assert result.vessel_name == "The Wanderer"
        assert result.policy_start_date == "2026-01-01"
        assert result.policy_end_date == "2025-12-31"
        assert result.insured_value == -500

    async def test_extract_from_minimal_document(self, ai_extractor):
        """Test extraction when some fields are missing."""
        document_text = """
        Simple policy for vessel 'Oceanic Voyager'.
        Policy number: TEST-123
        """

        result = await ai_extractor.extract_data(document_text)

        # At minimum, these should be extracted
        assert result.policy_number == "TEST-123"
        assert result.vessel_name == "Oceanic Voyager"
        # Dates and value might be None
        assert result.policy_start_date is None or isinstance(result.policy_start_date, str)
        assert result.policy_end_date is None or isinstance(result.policy_end_date, str)
        assert result.insured_value is None or isinstance(result.insured_value, (int, float))

    async def test_extract_with_different_date_formats(self, ai_extractor):
        """Test that AI can parse different date formats."""
        document_text = """
        Policy Number: DATE-TEST-001
        Vessel: MV Neptune
        Start Date: January 15, 2025
        End Date: 2025-12-31
        Insured Value: 1000000
        """

        result = await ai_extractor.extract_data(document_text)

        # AI should normalize dates to YYYY-MM-DD format
        assert result.policy_start_date == "2025-01-15"
        assert result.policy_end_date == "2025-12-31"

    async def test_extract_with_formatted_currency(self, ai_extractor):
        """Test that AI can extract numeric value from formatted currency."""
        document_text = """
        Policy: CURRENCY-001
        Vessel: Starlight Carrier
        Coverage: January 1, 2025 to December 31, 2025
        Total Insured Value: $2,500,000.00 USD
        """

        result = await ai_extractor.extract_data(document_text)

        # AI should extract just the number
        assert result.insured_value == 2500000
