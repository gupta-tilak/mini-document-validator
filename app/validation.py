"""Business validation logic for insurance documents."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List

from app.models import ExtractedData, ValidationResult

logger = logging.getLogger(__name__)


class DocumentValidator:
    """Validator for insurance document data."""

    def __init__(self, valid_vessels_path: str):
        """
        Initialize the validator with valid vessels list.
        
        Args:
            valid_vessels_path: Path to the JSON file containing valid vessel names
        """
        self.valid_vessels = self._load_valid_vessels(valid_vessels_path)

    def _load_valid_vessels(self, path: str) -> List[str]:
        """Load the list of valid vessel names from JSON file."""
        try:
            vessels_file = Path(path)
            if not vessels_file.exists():
                logger.error(f"Valid vessels file not found: {path}")
                return []

            with open(vessels_file, "r") as f:
                vessels = json.load(f)
                logger.info(f"Loaded {len(vessels)} valid vessels")
                return vessels
        except Exception as e:
            logger.error(f"Failed to load valid vessels: {e}")
            return []

    def validate(self, data: ExtractedData) -> List[ValidationResult]:
        """
        Run all validation rules against extracted data.
        
        Args:
            data: Extracted insurance document data
            
        Returns:
            List of validation results for each rule
        """
        results = [
            self._validate_date_consistency(data),
            self._validate_insured_value(data),
            self._validate_vessel_name(data),
            self._validate_completeness(data),
        ]
        return results

    def _validate_date_consistency(self, data: ExtractedData) -> ValidationResult:
        """
        Validate that policy end date is after start date.
        
        Rule: Date Consistency
        """
        if not data.policy_start_date or not data.policy_end_date:
            return ValidationResult(
                rule="Date Consistency",
                status="FAIL",
                message="Policy dates are incomplete or missing.",
            )

        try:
            start_date = datetime.fromisoformat(data.policy_start_date).date()
            end_date = datetime.fromisoformat(data.policy_end_date).date()

            if end_date > start_date:
                return ValidationResult(
                    rule="Date Consistency",
                    status="PASS",
                    message="Policy end date is after start date.",
                )
            else:
                return ValidationResult(
                    rule="Date Consistency",
                    status="FAIL",
                    message="Policy end date cannot be before the start date.",
                )
        except (ValueError, TypeError) as e:
            logger.error(f"Date parsing error: {e}")
            return ValidationResult(
                rule="Date Consistency",
                status="FAIL",
                message="Invalid date format in policy dates.",
            )

    def _validate_insured_value(self, data: ExtractedData) -> ValidationResult:
        """
        Validate that insured value is positive and greater than zero.
        
        Rule: Value Check
        """
        if data.insured_value is None:
            return ValidationResult(
                rule="Value Check",
                status="FAIL",
                message="Insured value is missing.",
            )

        if data.insured_value > 0:
            return ValidationResult(
                rule="Value Check",
                status="PASS",
                message="Insured value is valid.",
            )
        else:
            return ValidationResult(
                rule="Value Check",
                status="FAIL",
                message="Insured value must be a positive number.",
            )

    def _validate_vessel_name(self, data: ExtractedData) -> ValidationResult:
        """
        Validate that vessel name exists in approved list.
        
        Rule: Vessel Name Match
        """
        if not data.vessel_name:
            return ValidationResult(
                rule="Vessel Name Match",
                status="FAIL",
                message="Vessel name is missing.",
            )

        if data.vessel_name in self.valid_vessels:
            return ValidationResult(
                rule="Vessel Name Match",
                status="PASS",
                message=f"Vessel '{data.vessel_name}' is on the approved list.",
            )
        else:
            return ValidationResult(
                rule="Vessel Name Match",
                status="FAIL",
                message=f"Vessel '{data.vessel_name}' is not on the approved list.",
            )

    def _validate_completeness(self, data: ExtractedData) -> ValidationResult:
        """
        Validate that policy number is present and not empty.
        
        Rule: Completeness Check
        """
        if data.policy_number and data.policy_number.strip():
            return ValidationResult(
                rule="Completeness Check",
                status="PASS",
                message="Policy number is present.",
            )
        else:
            return ValidationResult(
                rule="Completeness Check",
                status="FAIL",
                message="Policy number is missing.",
            )
