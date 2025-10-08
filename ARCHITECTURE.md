# 🏗️ Architecture Documentation

## System Architecture Overview

This document provides a comprehensive view of the Insurance Document Validator's architecture, data flow, and component interactions.

---

## 🔄 Request Flow Diagram

```
┌─────────────┐
│   Client    │
│  (Browser/  │
│   cURL/     │
│   Python)   │
└──────┬──────┘
       │
       │ POST /validate
       │ {"document_text": "..."}
       ↓
┌──────────────────────────────────────┐
│         FastAPI Application          │
│              (main.py)               │
│                                      │
│  ┌────────────────────────────────┐ │
│  │  1. Request Validation         │ │
│  │     (Pydantic Models)          │ │
│  └────────────────────────────────┘ │
│                ↓                     │
│  ┌────────────────────────────────┐ │
│  │  2. AI Extraction Service      │ │
│  │     (app/ai_extractor.py)      │ │
│  │                                │ │
│  │  • Groq API Call              │ │
│  │  • JSON Mode                  │ │
│  │  • Prompt Engineering         │ │
│  └────────────────────────────────┘ │
│                ↓                     │
│  ┌────────────────────────────────┐ │
│  │  3. Business Validation        │ │
│  │     (app/validation.py)        │ │
│  │                                │ │
│  │  • Date Consistency           │ │
│  │  • Value Check                │ │
│  │  • Vessel Name Match          │ │
│  │  • Completeness Check         │ │
│  └────────────────────────────────┘ │
│                ↓                     │
│  ┌────────────────────────────────┐ │
│  │  4. Response Formation         │ │
│  │     (Pydantic Models)          │ │
│  └────────────────────────────────┘ │
└──────────────────────────────────────┘
       │
       │ JSON Response
       │ {extracted_data, validation_results}
       ↓
┌─────────────┐
│   Client    │
│  (Receives  │
│  Response)  │
└─────────────┘
```

---

## 📦 Component Architecture

### Layer 1: API Layer (main.py)
```python
Responsibilities:
- HTTP request/response handling
- Route definitions
- Error handling
- Lifespan management (startup/shutdown)

Key Components:
- FastAPI app instance
- /validate endpoint
- Health check endpoint
- Global exception handler
```

### Layer 2: Service Layer
```python
A. AI Extractor (app/ai_extractor.py)
   - Groq API integration
   - Prompt construction
   - JSON parsing
   - Error handling

B. Validator (app/validation.py)
   - Business rule execution
   - Vessel list management
   - Result aggregation
```

### Layer 3: Data Layer (app/models.py)
```python
Pydantic Models:
- DocumentRequest
- DocumentValidationResponse
- ExtractedData
- ValidationResult

Purpose: Type safety + runtime validation
```

### Layer 4: Configuration (app/config.py)
```python
Settings Management:
- Environment variables
- API configuration
- Defaults
- Validation
```

---

## 🔌 External Dependencies

### AI Service (Groq)
```
┌─────────────────────────────┐
│   Groq API                  │
│   (https://api.groq.com)    │
│                             │
│   Model: llama-3.3-70b-    │
│          versatile          │
│                             │
│   Features:                 │
│   • JSON Mode              │
│   • Free Tier              │
│   • Fast Inference         │
└─────────────────────────────┘
          ↑
          │ HTTPS Request
          │
┌─────────────────────────────┐
│   AI Extractor Service      │
│   (app/ai_extractor.py)     │
└─────────────────────────────┘
```

### Data Sources
```
┌─────────────────────────────┐
│   valid_vessels.json        │
│                             │
│   ["MV Neptune",            │
│    "Oceanic Voyager",       │
│    ...]                     │
└─────────────────────────────┘
          ↑
          │ File Read
          │
┌─────────────────────────────┐
│   Document Validator        │
│   (app/validation.py)       │
└─────────────────────────────┘
```

---

## 🧠 AI Extraction Process

### Step 1: Prompt Construction
```python
def _create_extraction_prompt(document_text: str) -> str:
    """
    Creates a precise prompt with:
    - Role definition (expert parser)
    - Clear instructions
    - Field descriptions
    - Format requirements
    - Output structure
    """
```

### Step 2: Groq API Call
```python
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {"role": "system", "content": "You are a precise..."},
        {"role": "user", "content": prompt}
    ],
    temperature=0.1,          # Low for consistency
    max_tokens=1024,
    response_format={"type": "json_object"}  # JSON Mode
)
```

### Step 3: Response Parsing
```python
content = response.choices[0].message.content
extracted_dict = json.loads(content)
return ExtractedData(**extracted_dict)  # Pydantic validation
```

---

## ✅ Validation Pipeline

### Validation Rules Flow
```
ExtractedData
    ↓
┌─────────────────────────┐
│  1. Date Consistency    │
│  Check: end > start     │
│  Status: PASS/FAIL      │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  2. Value Check         │
│  Check: value > 0       │
│  Status: PASS/FAIL      │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  3. Vessel Name Match   │
│  Check: in approved     │
│  Status: PASS/FAIL      │
└─────────────────────────┘
    ↓
┌─────────────────────────┐
│  4. Completeness Check  │
│  Check: not null/empty  │
│  Status: PASS/FAIL      │
└─────────────────────────┘
    ↓
List[ValidationResult]
```

---

## 🔒 Error Handling Strategy

### Error Categories
```python
1. AI Extraction Errors
   - Authentication (401)
   - JSON parsing errors
   - API timeouts
   → Return 500 with descriptive message

2. Validation Errors
   - Invalid request format
   - Missing required fields
   → Return 422 with validation details

3. Business Logic Errors
   - Date inconsistencies
   - Invalid values
   → Return 200 with FAIL status

4. Unexpected Errors
   - Caught by global handler
   → Return 500 with generic message
```

### Error Flow
```
Request → Validation Error? → 422 Response
       → AI Error? → 500 Response
       → Business Logic? → 200 with FAIL
       → Success → 200 with PASS
```

---

## 📊 Data Models

### Request Model
```python
class DocumentRequest(BaseModel):
    document_text: str  # Required, min_length=1
```

### Response Model
```python
class DocumentValidationResponse(BaseModel):
    extracted_data: ExtractedData
    validation_results: List[ValidationResult]
```

### Extracted Data Model
```python
class ExtractedData(BaseModel):
    policy_number: Optional[str]
    vessel_name: Optional[str]
    policy_start_date: Optional[str]  # YYYY-MM-DD
    policy_end_date: Optional[str]    # YYYY-MM-DD
    insured_value: Optional[float]
```

### Validation Result Model
```python
class ValidationResult(BaseModel):
    rule: str
    status: Literal["PASS", "FAIL"]
    message: str
```

---

## 🔧 Configuration Management

### Settings Hierarchy
```
1. Environment Variables (.env)
   ↓
2. Pydantic Settings (app/config.py)
   ↓
3. Application (main.py)
```

### Environment Variables
```bash
GROQ_API_KEY=gsk_...          # Required
GROQ_MODEL=llama-3.3-70b-versatile  # Optional
GROQ_TEMPERATURE=0.1          # Optional
GROQ_MAX_TOKENS=1024          # Optional
VALID_VESSELS_PATH=...        # Optional
```

---

## 🧪 Testing Architecture

### Test Strategy
```
Unit Tests (tests/test_validation.py)
    ↓
    Tests business logic in isolation
    No external dependencies

API Tests (tests/test_api.py)
    ↓
    Mocks AI extractor
    Tests endpoint behavior

Integration Tests (tests/test_ai_integration.py)
    ↓
    Real AI calls (requires API key)
    End-to-end validation
```

### Mocking Strategy
```python
# In tests/test_api.py
@patch("main.ai_extractor")
def test_validate_success(mock_extractor):
    mock_extractor.extract_data = AsyncMock(
        return_value=ExtractedData(...)
    )
    # Test endpoint without real AI call
```

---

## 🐳 Deployment Architecture

### Docker Layers
```
┌─────────────────────────┐
│  Python 3.12 Base Image │
└─────────────────────────┘
           ↓
┌─────────────────────────┐
│  Install Dependencies   │
│  (pip install)          │
└─────────────────────────┘
           ↓
┌─────────────────────────┐
│  Copy Application Code  │
└─────────────────────────┘
           ↓
┌─────────────────────────┐
│  Create Non-Root User   │
└─────────────────────────┘
           ↓
┌─────────────────────────┐
│  Expose Port 8000       │
└─────────────────────────┘
           ↓
┌─────────────────────────┐
│  Run Uvicorn Server     │
└─────────────────────────┘
```

### Docker Compose Stack
```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    env_file: .env
    volumes: [./provided_assets:/app/provided_assets:ro]
    restart: unless-stopped
    healthcheck: ...
```

---

## 🚀 Scalability Considerations

### Current Architecture
- Async/await for concurrent requests
- Stateless design (no session storage)
- External AI service (scales independently)

### Future Enhancements
```
1. Add Caching Layer
   Redis for AI response caching

2. Queue-Based Processing
   Celery for async document processing

3. Database Layer
   PostgreSQL for audit trail

4. Load Balancing
   Multiple instances behind nginx

5. Rate Limiting
   Protect against abuse
```

---

## 📈 Performance Characteristics

### Response Times
- AI Extraction: ~1-3 seconds
- Validation Logic: <10ms
- Total Response: ~1-3 seconds

### Bottlenecks
1. Groq API call (network latency)
2. JSON parsing
3. File I/O (vessel list)

### Optimizations
- Cache vessel list in memory ✅
- Use async for AI calls ✅
- Low temperature for faster inference ✅

---

## 🔐 Security Measures

### Implemented
- ✅ Environment variable for API key
- ✅ Non-root Docker user
- ✅ Input validation (Pydantic)
- ✅ Error message sanitization
- ✅ HTTPS for AI communication

### Recommended for Production
- [ ] API rate limiting
- [ ] Request authentication
- [ ] Input sanitization (XSS prevention)
- [ ] Logging sensitive data filtering
- [ ] CORS configuration

---

## 📝 Logging Strategy

### Log Levels
```python
INFO:  Application startup, API requests
ERROR: AI failures, unexpected errors
DEBUG: Detailed execution flow (dev only)
```

### Log Format
```
%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

### What's Logged
- Application startup/shutdown
- API requests with extracted data
- Validation results
- AI responses
- Errors with stack traces

---

## 🔄 Lifecycle Management

### Startup (Lifespan)
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    settings = get_settings()
    ai_extractor = AIExtractor(settings)
    validator = DocumentValidator(...)
    yield
    # Shutdown
    # Cleanup if needed
```

### Runtime
- Handle requests
- Call AI service
- Execute validations
- Return responses

### Shutdown
- Clean up resources
- Close connections
- Log shutdown

---

## 🎯 Design Principles Applied

1. **Single Responsibility**: Each module has one job
2. **Dependency Injection**: Services injected, not instantiated
3. **Interface Segregation**: Pydantic models define contracts
4. **Open/Closed**: Easy to add new validation rules
5. **DRY**: No code duplication
6. **KISS**: Simple, straightforward design
7. **YAGNI**: Only implemented required features

---

This architecture is designed to be:
- ✅ **Maintainable**: Clear separation of concerns
- ✅ **Testable**: Easy to mock and test
- ✅ **Scalable**: Async design, stateless
- ✅ **Secure**: Input validation, env vars
- ✅ **Observable**: Comprehensive logging
- ✅ **Documented**: Inline docs + external guides

