# Getting Started with Insurance Document Validator

This guide will help you get the application up and running in minutes.

## Prerequisites

- Python 3.11 or higher
- A Groq API key (free at https://console.groq.com)

## Quick Start (5 minutes)

### Option 1: Using the setup script (Recommended)

```bash
# Run the automated setup script
./setup.sh
```

This script will:
1. Check your Python version
2. Create a virtual environment
3. Install all dependencies
4. Set up your `.env` file
5. Optionally run tests

### Option 2: Manual Setup

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -e .

# 3. Set up environment variables
cp .env.example .env
# Edit .env and add your Groq API key
```

## Getting Your Groq API Key

1. Visit https://console.groq.com
2. Sign up for a free account (no credit card required)
3. Go to API Keys section
4. Create a new API key
5. Copy the key and paste it in your `.env` file:

```env
GROQ_API_KEY=gsk_your_actual_api_key_here
```

## Running the Application

```bash
# Start the server
python main.py
```

The server will start on `http://localhost:8000`

## Testing the API

### Option 1: Using the test script

```bash
# This will test both sample documents
python test_api_manually.py
```

### Option 2: Using cURL

Test with passing document:
```bash
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_pass.txt)\"}"
```

Test with failing document:
```bash
curl -X POST "http://localhost:8000/validate" \
  -H "Content-Type: application/json" \
  -d "{\"document_text\": \"$(cat provided_assets/sample_document_fail.txt)\"}"
```

### Option 3: Interactive API Documentation

Visit http://localhost:8000/docs in your browser for Swagger UI where you can:
- See all endpoints
- Try out the API interactively
- View request/response schemas

### Option 4: Using Python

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

## Running Tests

```bash
# Run all tests
pytest -v

# Run specific test file
pytest tests/test_validation.py -v

# Run with coverage
pytest --cov=app --cov-report=term-missing

# Run integration tests (requires valid API key)
# First, edit tests/test_ai_integration.py and set skipif to False
pytest tests/test_ai_integration.py -v
```

## Code Quality

```bash
# Format code
black .

# Lint code
ruff check .

# Fix linting issues
ruff check --fix .
```

## Docker Deployment

```bash
# Build image
docker build -t insurance-validator .

# Run container
docker run -p 8000:8000 --env-file .env insurance-validator

# Or use docker-compose
docker-compose up
```

## Project Structure

```
mini-document-validator/
├── app/                      # Application code
│   ├── __init__.py
│   ├── config.py            # Settings management
│   ├── models.py            # Pydantic models
│   ├── ai_extractor.py      # AI extraction service
│   └── validation.py        # Business validation logic
├── tests/                    # Test suite
│   ├── test_api.py          # API endpoint tests
│   ├── test_validation.py   # Validation logic tests
│   └── test_ai_integration.py  # AI integration tests
├── provided_assets/          # Sample data
│   ├── sample_document_pass.txt
│   ├── sample_document_fail.txt
│   └── valid_vessels.json
├── main.py                   # FastAPI application entry point
├── pyproject.toml           # Project dependencies
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose configuration
├── .env.example             # Environment variables template
└── README.md                # Full documentation
```

## Common Issues

### Issue: `ModuleNotFoundError: No module named 'app'`
**Solution**: Make sure you've installed the package: `pip install -e .`

### Issue: `groq.AuthenticationError: Invalid API Key`
**Solution**: Check that your `.env` file has the correct `GROQ_API_KEY`

### Issue: Tests failing
**Solution**: Ensure dev dependencies are installed: `pip install -e ".[dev]"`

### Issue: Port 8000 already in use
**Solution**: Either kill the process using port 8000 or change the port:
```bash
uvicorn main:app --port 8080
```

## Next Steps

Once you have the API running:

1. **Explore the interactive docs**: Visit http://localhost:8000/docs
2. **Test with your own documents**: Try the `/validate` endpoint with custom insurance documents
3. **Customize validation rules**: Edit `app/validation.py` to add your own business rules
4. **Extend the AI prompt**: Modify `app/ai_extractor.py` to extract additional fields
5. **Deploy to production**: Use the provided Dockerfile for cloud deployment

## Getting Help

- Check the main [README.md](README.md) for detailed documentation
- Review the code comments for implementation details
- Examine the tests for usage examples

## Tips for Success

1. **Start simple**: Test with the provided sample documents first
2. **Monitor logs**: The application logs all AI responses and validation results
3. **Use JSON mode**: The AI is configured to return structured JSON reliably
4. **Handle errors**: The API has proper error handling for production use
5. **Write tests**: Add tests for any new validation rules you create

---

**Ready to go!** 🚀

If you followed these steps, you should have a fully functional insurance document validator running locally.
