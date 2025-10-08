"""
Example API Responses for Insurance Document Validator

This file shows actual expected responses from the /validate endpoint
for both passing and failing validation scenarios.
"""

# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: PASSING DOCUMENT (sample_document_pass.txt)
# ═══════════════════════════════════════════════════════════════════════════

PASSING_DOCUMENT = """
*** OFFICIAL COVER NOTE - GLOBAL MARINE ASSURANCE ***

This document confirms the marine insurance policy details for the vessel specified below. 
Please review all sections for accuracy.

The policy, identified by reference number HM-2025-10-A4B, has been issued for the vessel 
named 'MV Neptune'.

Coverage Period:
- Policy Effective Date: November 1st, 2025
- Policy Expiration Date: October 31st, 2026

Financials:
- Total Insured Value: $5,000,000 USD

This cover note is subject to the terms and conditions outlined in the full policy documentation.
"""

PASSING_RESPONSE = {
    "extracted_data": {
        "policy_number": "HM-2025-10-A4B",
        "vessel_name": "MV Neptune",
        "policy_start_date": "2025-11-01",
        "policy_end_date": "2026-10-31",
        "insured_value": 5000000
    },
    "validation_results": [
        {
            "rule": "Date Consistency",
            "status": "PASS",
            "message": "Policy end date is after start date."
        },
        {
            "rule": "Value Check",
            "status": "PASS",
            "message": "Insured value is valid."
        },
        {
            "rule": "Vessel Name Match",
            "status": "PASS",
            "message": "Vessel 'MV Neptune' is on the approved list."
        },
        {
            "rule": "Completeness Check",
            "status": "PASS",
            "message": "Policy number is present."
        }
    ]
}

# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: FAILING DOCUMENT (sample_document_fail.txt)
# ═══════════════════════════════════════════════════════════════════════════

FAILING_DOCUMENT = """
TO: Underwriting Team
FROM: Junior Analyst
SUBJECT: URGENT CORRECTION - Policy for 'The Wanderer'

Hi Team,

Please see the notes below for the vessel 'The Wanderer'. We need to correct the records 
immediately. The policy ID is still pending from the broker, so that field is blank for now.

The main issue is the coverage timeline. The client initially requested coverage from 
Jan 1, 2026, but the actual policy term is set to expire on Dec 31, 2025, which is 
obviously incorrect and needs to be flagged.

Also, there was a data entry error on the value. It was entered as a positive sum, but 
it should be recorded as a debit of 500 dollars due to a prior claim. Please mark the 
insured value as -500 for now until we resolve this.

This is not a standard vessel and it is not on the primary approved list.

Thanks,
Alex
"""

FAILING_RESPONSE = {
    "extracted_data": {
        "policy_number": None,
        "vessel_name": "The Wanderer",
        "policy_start_date": "2026-01-01",
        "policy_end_date": "2025-12-31",
        "insured_value": -500
    },
    "validation_results": [
        {
            "rule": "Date Consistency",
            "status": "FAIL",
            "message": "Policy end date cannot be before the start date."
        },
        {
            "rule": "Value Check",
            "status": "FAIL",
            "message": "Insured value must be a positive number."
        },
        {
            "rule": "Vessel Name Match",
            "status": "FAIL",
            "message": "Vessel 'The Wanderer' is not on the approved list."
        },
        {
            "rule": "Completeness Check",
            "status": "FAIL",
            "message": "Policy number is missing."
        }
    ]
}

# ═══════════════════════════════════════════════════════════════════════════
# APPROVED VESSELS LIST
# ═══════════════════════════════════════════════════════════════════════════

VALID_VESSELS = [
    "MV Neptune",
    "Oceanic Voyager",
    "Starlight Carrier",
    "The Sea Serpent",
    "Ironclad Freighter"
]

# ═══════════════════════════════════════════════════════════════════════════
# CURL COMMANDS TO TEST
# ═══════════════════════════════════════════════════════════════════════════

"""
# Test with passing document:
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d '{"document_text": "*** OFFICIAL COVER NOTE - GLOBAL MARINE ASSURANCE ***\n\nThis document confirms the marine insurance policy details for the vessel specified below.\n\nThe policy, identified by reference number HM-2025-10-A4B, has been issued for the vessel named '\''MV Neptune'\''.\n\nCoverage Period:\n- Policy Effective Date: November 1st, 2025\n- Policy Expiration Date: October 31st, 2026\n\nFinancials:\n- Total Insured Value: $5,000,000 USD"}'

# Or use the file:
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_pass.txt)\"}"

# Test with failing document:
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_fail.txt)\"}"
"""

# ═══════════════════════════════════════════════════════════════════════════
# PYTHON USAGE EXAMPLE
# ═══════════════════════════════════════════════════════════════════════════

"""
import requests

# Example 1: Passing document
response = requests.post(
    "http://localhost:8000/validate",
    json={"document_text": PASSING_DOCUMENT}
)
print(response.json())
# Expected: All validations PASS

# Example 2: Failing document
response = requests.post(
    "http://localhost:8000/validate",
    json={"document_text": FAILING_DOCUMENT}
)
print(response.json())
# Expected: All validations FAIL
"""

# ═══════════════════════════════════════════════════════════════════════════
# VALIDATION RULES SUMMARY
# ═══════════════════════════════════════════════════════════════════════════

VALIDATION_RULES = {
    "Date Consistency": {
        "rule": "Policy end date must be after start date",
        "pass_condition": "end_date > start_date",
        "fail_message": "Policy end date cannot be before the start date."
    },
    "Value Check": {
        "rule": "Insured value must be positive and greater than zero",
        "pass_condition": "insured_value > 0",
        "fail_message": "Insured value must be a positive number."
    },
    "Vessel Name Match": {
        "rule": "Vessel name must exist in approved list",
        "pass_condition": "vessel_name in VALID_VESSELS",
        "fail_message": "Vessel '{vessel_name}' is not on the approved list."
    },
    "Completeness Check": {
        "rule": "Policy number must be present and non-empty",
        "pass_condition": "policy_number is not None and policy_number.strip() != ''",
        "fail_message": "Policy number is missing."
    }
}
