# Quick Reference Card

## 🚀 Common Commands

### Setup & Installation
```bash
# Automated setup
./setup.sh

# Manual setup
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
# Edit .env and add GROQ_API_KEY
```

### Running the Application
```bash
# Start server
python main.py

# Or with uvicorn
uvicorn main:app --reload

# With custom port
uvicorn main:app --port 8080
```

### Testing
```bash
# All tests
pytest -v

# Specific file
pytest tests/test_validation.py -v

# With coverage
pytest --cov=app --cov-report=term-missing

# Manual API test
python test_api_manually.py
```

### Code Quality
```bash
# Format code
black .

# Check linting
ruff check .

# Auto-fix linting
ruff check --fix .
```

### Docker
```bash
# Using docker-compose (recommended)
docker-compose up
docker-compose down

# Manual docker
docker build -t insurance-validator .
docker run -p 8000:8000 --env-file .env insurance-validator
```

---

## 📡 API Endpoints

### `GET /`
Health check endpoint
```bash
curl http://localhost:8000/
```

### `POST /validate`
Validate insurance document
```bash
curl -X POST http://localhost:8000/validate \
  -H "Content-Type: application/json" \
  -d '{"document_text": "..."}'
```

### Interactive Docs
```
http://localhost:8000/docs      # Swagger UI
http://localhost:8000/redoc     # ReDoc
```

---

## 🔑 Environment Variables

Required:
- `GROQ_API_KEY` - Your Groq API key (get from https://console.groq.com)

Optional:
- `GROQ_MODEL` - Model to use (default: `llama-3.3-70b-versatile`)
- `GROQ_TEMPERATURE` - Temperature (default: `0.1`)
- `GROQ_MAX_TOKENS` - Max tokens (default: `1024`)
- `VALID_VESSELS_PATH` - Path to vessels JSON (default: `provided_assets/valid_vessels.json`)

---

## 📁 Project Structure

```
mini-document-validator/
├── app/                    # Application code
│   ├── config.py          # Settings
│   ├── models.py          # Pydantic models
│   ├── ai_extractor.py    # AI service
│   └── validation.py      # Business logic
├── tests/                 # Test suite
├── provided_assets/       # Sample documents
├── main.py               # FastAPI app
├── pyproject.toml        # Dependencies
├── Dockerfile            # Docker config
└── README.md             # Documentation
```

---

## ✅ Validation Rules

1. **Date Consistency** - End date must be after start date
2. **Value Check** - Insured value must be positive (> 0)
3. **Vessel Name Match** - Vessel must be in approved list
4. **Completeness Check** - Policy number must be present

---

## 🐛 Troubleshooting

### ModuleNotFoundError
```bash
pip install -e .
```

### Invalid API Key
```bash
# Check .env file
cat .env
# Should contain: GROQ_API_KEY=gsk_...
```

### Port Already in Use
```bash
# Change port
uvicorn main:app --port 8080
```

### Tests Failing
```bash
# Install dev dependencies
pip install -e ".[dev]"
```

---

## 📊 Response Format

### Success Response
```json
{
  "extracted_data": {
    "policy_number": "string",
    "vessel_name": "string",
    "policy_start_date": "YYYY-MM-DD",
    "policy_end_date": "YYYY-MM-DD",
    "insured_value": number
  },
  "validation_results": [
    {
      "rule": "string",
      "status": "PASS" | "FAIL",
      "message": "string"
    }
  ]
}
```

---

## 🔗 Useful URLs

- **API Documentation**: http://localhost:8000/docs
- **Groq Console**: https://console.groq.com
- **Health Check**: http://localhost:8000/

---

## 📚 Documentation Files

- `README.md` - Complete documentation
- `GETTING_STARTED.md` - Setup guide
- `SUBMISSION.md` - Assignment summary
- `QUICK_REFERENCE.md` - This file

---

## 💡 Tips

1. Always activate venv: `source .venv/bin/activate`
2. Use interactive docs for testing: `/docs`
3. Check logs for AI responses
4. Tests must pass before deploying
5. Use Docker for production

---

**Happy Coding! 🎉**
