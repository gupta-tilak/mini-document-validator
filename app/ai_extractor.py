"""AI extraction service using Google Gemini API."""

import json
import logging
from typing import Dict, Any

import google.generativeai as genai

from app.config import Settings
from app.models import ExtractedData

logger = logging.getLogger(__name__)


class AIExtractor:
    """Service for extracting structured data from insurance documents using AI."""

    def __init__(self, settings: Settings):
        """Initialize the AI extractor with Gemini client."""
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(
            model_name=settings.gemini_model,
            generation_config={
                "temperature": settings.gemini_temperature,
                "max_output_tokens": settings.gemini_max_tokens,
                "response_mime_type": "application/json",  # JSON mode for structured output
            }
        )
        self.temperature = settings.gemini_temperature
        self.max_tokens = settings.gemini_max_tokens

    def _create_extraction_prompt(self, document_text: str) -> str:
        """Create a precise prompt for AI extraction."""
        return f"""You are an expert insurance document parser. Your task is to extract key information from the provided insurance document text.

Carefully analyze the document and extract the following fields:
1. policy_number: The policy reference number or ID
2. vessel_name: The name of the insured vessel or ship
3. policy_start_date: The policy effective/start date (format as YYYY-MM-DD)
4. policy_end_date: The policy expiration/end date (format as YYYY-MM-DD)
5. insured_value: The total insured value as a number (extract only the numeric value, no currency symbols)

Important instructions:
- If a field is not found or is unclear, set it to null
- For dates, convert any written format (e.g., "November 1st, 2025") to YYYY-MM-DD format (e.g., "2025-11-01")
- For insured_value, extract only the numeric value. If it shows a negative value or debit, preserve the negative sign
- Be precise and only extract information that is clearly stated in the document
- Return ONLY valid JSON with these exact field names

Document text:
{document_text}

Return the extracted data as a JSON object with the following structure:
{{
    "policy_number": "string or null",
    "vessel_name": "string or null",
    "policy_start_date": "YYYY-MM-DD or null",
    "policy_end_date": "YYYY-MM-DD or null",
    "insured_value": number or null
}}"""

    async def extract_data(self, document_text: str) -> ExtractedData:
        """
        Extract structured data from document text using Gemini AI.
        
        Args:
            document_text: Raw text of the insurance document
            
        Returns:
            ExtractedData: Structured data extracted from the document
            
        Raises:
            Exception: If AI extraction fails
        """
        try:
            prompt = self._create_extraction_prompt(document_text)

            # Call Gemini API with JSON mode for structured output
            response = self.model.generate_content(prompt)

            # Parse the AI response
            content = response.text
            logger.info(f"AI Response: {content}")

            # Parse JSON and validate with Pydantic
            extracted_dict = json.loads(content)
            return ExtractedData(**extracted_dict)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            raise Exception("AI returned invalid JSON format")
        except Exception as e:
            logger.error(f"AI extraction failed: {e}")
            raise Exception(f"Failed to extract data from document: {str(e)}")
