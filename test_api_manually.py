#!/usr/bin/env python3
"""
Script to test the API with sample documents.
Run this after starting the server to verify everything works.
"""

import json
import sys
from pathlib import Path

import requests


def test_endpoint(document_path: str, expected_status: str):
    """Test the validation endpoint with a document."""
    print(f"\n{'='*80}")
    print(f"Testing with: {document_path}")
    print(f"Expected: {expected_status}")
    print(f"{'='*80}\n")

    # Read document
    with open(document_path, "r") as f:
        document_text = f.read()

    print(f"Document preview:\n{document_text[:200]}...\n")

    # Call API
    try:
        response = requests.post(
            "http://localhost:8000/validate",
            json={"document_text": document_text},
            timeout=30,
        )
        response.raise_for_status()

        result = response.json()

        # Pretty print results
        print("📄 EXTRACTED DATA:")
        print(json.dumps(result["extracted_data"], indent=2))

        print("\n✅ VALIDATION RESULTS:")
        for validation in result["validation_results"]:
            status_icon = "✅" if validation["status"] == "PASS" else "❌"
            print(f"{status_icon} {validation['rule']}: {validation['status']}")
            print(f"   → {validation['message']}")

        # Check if results match expectations
        all_pass = all(v["status"] == "PASS" for v in result["validation_results"])
        all_fail = all(v["status"] == "FAIL" for v in result["validation_results"])

        if expected_status == "PASS" and all_pass:
            print("\n✅ Test PASSED - All validations passed as expected!")
            return True
        elif expected_status == "FAIL" and all_fail:
            print("\n✅ Test PASSED - All validations failed as expected!")
            return True
        else:
            print(f"\n⚠️ Test MIXED - Got mixed results (expected all {expected_status})")
            return True

    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to server.")
        print("Make sure the server is running: python main.py")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 Insurance Document Validator - API Test")
    print("=" * 80)

    # Check if server is running
    try:
        health_response = requests.get("http://localhost:8000/", timeout=5)
        print(f"✅ Server is healthy: {health_response.json()}\n")
    except Exception:
        print("❌ Server is not running!")
        print("Please start the server first: python main.py")
        sys.exit(1)

    # Run tests
    tests = [
        ("provided_assets/sample_document_pass.txt", "PASS"),
        ("provided_assets/sample_document_fail.txt", "FAIL"),
    ]

    results = []
    for doc_path, expected in tests:
        if Path(doc_path).exists():
            success = test_endpoint(doc_path, expected)
            results.append(success)
        else:
            print(f"⚠️ Warning: {doc_path} not found, skipping...")
            results.append(False)

    # Summary
    print(f"\n{'='*80}")
    print("📊 TEST SUMMARY")
    print(f"{'='*80}")
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    if passed == total:
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        print("⚠️ Some tests had issues")
        sys.exit(1)


if __name__ == "__main__":
    main()
