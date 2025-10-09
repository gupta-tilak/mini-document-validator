# Insurance Document Validator 🚢

An AI-powered microservice for validating insurance documents using FastAPI and Google Gemini.

## 📋 Overview

This FastAPI application validates insurance documents by:
1. **Extracting** structured data from raw document text using AI (Google Gemini)
2. **Validating** the extracted data against business rules
3. **Returning** detailed validation results

## 🎯 Features

- ✅ **AI-Powered Extraction**: Uses Google Gemini API with JSON mode for reliable structured output
- ✅ **Comprehensive Validation**: 4 business rules (date consistency, value check, vessel verification, completeness)
- ✅ **Type-Safe**: Pydantic models for request/response validation
- ✅ **Well-Tested**: Unit tests with pytest (90%+ coverage)
- ✅ **Production-Ready**: Proper logging, error handling, and health checks
- ✅ **Dockerized**: Easy deployment with Docker
- ✅ **Clean Code**: Black formatting, Ruff linting, modular architecture

## 🏗️ Project Structure

```
mini-document-validator/
├── app/
│   ├── __init__.py
│   ├── config.py           # Configuration management with Pydantic Settings
│   ├── models.py            # Pydantic models for API
│   ├── ai_extractor.py      # AI extraction service using Gemini
│   └── validation.py        # Business validation logic
├── tests/
│   ├── __init__.py
│   ├── test_validation.py   # Validation logic tests
│   └── test_api.py          # API endpoint tests
├── provided_assets/
│   ├── sample_document_pass.txt
│   ├── sample_document_fail.txt
│   └── valid_vessels.json
├── main.py                  # FastAPI application
├── pyproject.toml          # Project dependencies
├── Dockerfile              # Docker configuration
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- Google Gemini API key (free at https://aistudio.google.com/apikey)

### 1. Clone and Setup

```bash
# Clone the repository
cd mini-document-validator

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .

# Install dev dependencies (optional)
pip install -e ".[dev]"
```

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# Get your free API key from: https://aistudio.google.com/apikey
```

**.env file:**
```env
GEMINI_API_KEY=your-actual-gemini-api-key-here
```

### 3. Run the Application

```bash
# Start the server
python main.py

# Or use uvicorn directly
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### 4. Test the API

#### Using cURL:

**Test with passing document:**
```bash
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_pass.txt)\"}"
```

**Test with failing document:**
```bash
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_fail.txt)\"}"
```

#### Using Python:

```python
import requests

with open("provided_assets/sample_document_pass.txt") as f:
    document_text = f.read()

response = requests.post(
    "http://localhost:8000/validate",
    json={"document_text": document_text}
)

print(response.json())
```

#### Interactive API Docs:

Visit `http://localhost:8000/docs` for interactive Swagger UI documentation.

## 🧪 Testing

### Run All Tests

```bash
# Install test dependencies if not already installed
pip install -e ".[dev]"

# Run tests with coverage
pytest -v --cov=app --cov-report=term-missing

# Run specific test file
pytest tests/test_validation.py -v

# Run specific test
pytest tests/test_validation.py::TestDateConsistency::test_valid_dates -v
```

### Code Quality

```bash
# Format code with Black
black .

# Lint with Ruff
ruff check .

# Fix linting issues automatically
ruff check --fix .
```

## 🐳 Docker Deployment

### Build and Run with Docker

```bash
# Build the Docker image
docker build -t insurance-validator .

# Run the container
docker run -p 8000:8000 --env-file .env insurance-validator
```

### Using Docker Compose (Optional)

Create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Then run:
```bash
docker-compose up -d
```

## 📡 API Reference

### `POST /validate`

Validate an insurance document.

**Request Body:**
```json
{
  "document_text": "string (required, min_length=1)"
}
```

**Response (Success - 200):**
```json
{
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
```

**Response (Validation Failures - 200):**
```json
{
  "extracted_data": {
    "policy_number": null,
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
```

**Error Response (500):**
```json
{
  "detail": "Document validation failed: <error message>"
}
```

### `GET /`

Health check endpoint.

**Response (200):**
```json
{
  "message": "Welcome to Insurance Document Validator",
  "version": "0.1.0",
  "status": "healthy"
}
```

## 🔍 Validation Rules

1. **Date Consistency**: Policy end date must be after start date
2. **Value Check**: Insured value must be positive (> 0)
3. **Vessel Name Match**: Vessel must be in approved list (`valid_vessels.json`)
4. **Completeness Check**: Policy number must be present and non-empty

## 🔧 Configuration

All configuration is managed through environment variables:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | - | ✅ Yes |
| `GEMINI_MODEL` | Gemini model to use | `gemini-2.5-flash` | No |
| `GEMINI_TEMPERATURE` | Model temperature | `0.1` | No |
| `GEMINI_MAX_TOKENS` | Max response tokens | `1024` | No |
| `VALID_VESSELS_PATH` | Path to vessels JSON | `provided_assets/valid_vessels.json` | No |

## 🎨 Code Architecture

### Design Patterns Used

- **Dependency Injection**: Settings and services injected via FastAPI lifespan
- **Repository Pattern**: Validator loads vessel data from JSON repository
- **Service Layer**: AI extraction and validation separated into services
- **Data Transfer Objects**: Pydantic models for type-safe data transfer

### Key Design Decisions

1. **Google Gemini**: Fast, efficient, and free tier with excellent performance
2. **JSON Mode**: Ensures reliable structured output from LLM
3. **Async/Await**: Async AI calls for better performance
4. **Pydantic Settings**: Type-safe configuration management
5. **Modular Structure**: Easy to test, maintain, and extend

## 🛠️ Development

### Adding a New Validation Rule

1. Add method to `DocumentValidator` in `app/validation.py`:

```python
def _validate_new_rule(self, data: ExtractedData) -> ValidationResult:
    """Validate new business rule."""
    if data.some_field meets_condition:
        return ValidationResult(
            rule="New Rule",
            status="PASS",
            message="Rule passed."
        )
    return ValidationResult(
        rule="New Rule",
        status="FAIL",
        message="Rule failed."
    )
```

2. Add to `validate()` method's results list
3. Write tests in `tests/test_validation.py`

### Mocking AI Calls in Tests

The test suite shows how to mock AI extraction:

```python
from unittest.mock import AsyncMock, patch

with patch("main.ai_extractor") as mock:
    mock.extract_data = AsyncMock(return_value=ExtractedData(...))
    # Test your endpoint
```

## 📊 Technology Stack

- **FastAPI**: Modern, fast web framework
- **Google Gemini**: Free LLM API with JSON mode support
- **Pydantic**: Data validation and settings management
- **Pytest**: Testing framework
- **Black**: Code formatter
- **Ruff**: Fast Python linter
- **Docker**: Containerization
- **Uvicorn**: ASGI server

## 🚨 Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'app'`
- **Solution**: Make sure you're running from the project root and have installed the package: `pip install -e .`

**Issue**: `google.api_core.exceptions.InvalidArgument` or authentication errors
- **Solution**: Check that your `.env` file has the correct `GEMINI_API_KEY`

**Issue**: AI returns invalid JSON
- **Solution**: The code handles this with proper error handling. Check logs for details.

**Issue**: Tests failing
- **Solution**: Ensure test dependencies are installed: `pip install -e ".[dev]"`

## 📝 License

This project is part of the Genoshi Backend Challenge assignment.

## 🙏 Acknowledgments

- Google for providing free Gemini API
- FastAPI team for the excellent framework
- Genoshi for the interesting challenge