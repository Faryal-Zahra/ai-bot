# 🤖 AI Code Review Bot
**Phase 6: Mastery & Real-World Applications**

An intelligent code review tool powered by **LangChain** + **Claude/GPT-4** that analyzes your code for bugs, security issues, performance problems, and style violations — then suggests improvements.

---

## 🏗️ Project Structure

```
ai-code-review-bot/
├── backend/
│   ├── app.py            # FastAPI REST API
│   ├── code_reviewer.py  # LangChain review engine
│   └── cli.py            # Command-line interface
├── frontend/
│   └── index.html        # Web UI (no build step needed)
├── tests/
│   └── test_reviewer.py  # Pytest test suite
├── requirements.txt
├── pytest.ini
├── .env.example
└── README.md
```

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API Key
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY or OPENAI_API_KEY
```

### 3. Start the Backend API
```bash
cd backend
uvicorn app:app --reload
# → API running at http://localhost:8000
# → Docs at http://localhost:8000/docs
```

### 4. Open the Web UI
Open `frontend/index.html` in your browser. Paste code, click **Review Code**.

---

## 🖥️ CLI Usage

```bash
cd backend

# Review a Python file
python cli.py --file myscript.py

# Review JavaScript
python cli.py --file app.js --language javascript

# Focus on specific areas only
python cli.py --file server.py --focus security bugs

# Pipe code via stdin
echo "def foo(x): return x/0" | python cli.py --stdin --language python

# Auto-detects language from file extension
python cli.py -f main.go
```

---

## 🔌 REST API

### `POST /review`
```json
{
  "code": "def foo(x):\n    return x/0",
  "language": "python",
  "focus_areas": ["bugs", "security", "performance", "style"]
}
```

**Response:**
```json
{
  "summary": "Code has a critical division by zero bug.",
  "score": 30,
  "issues": [
    {
      "severity": "critical",
      "category": "bug",
      "line_hint": "return x/0",
      "description": "Division by zero will always raise ZeroDivisionError.",
      "fix": "Add a guard: if x == 0: return None"
    }
  ],
  "suggestions": ["Add type hints", "Write docstrings"],
  "improved_code": "def foo(x: float) -> float | None:\n    if x == 0:\n        return None\n    return 1 / x"
}
```

### Other Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| GET | `/health` | Health status |
| GET | `/languages` | Supported languages |
| GET | `/docs` | Swagger UI (auto-generated) |

---

## 🧪 Running Tests

```bash
# Run all tests (no API key needed — uses mocks)
pytest tests/ -v

# With coverage
pytest tests/ -v --tb=short
```

Tests cover:
- ✅ JSON parsing (valid, fenced, edge cases)
- ✅ Score clamping (0–100 range)
- ✅ Issue field validation
- ✅ API endpoint validation (400 for empty/too-long code)
- ✅ LangChain chain invocation (mocked)

---

## 🧠 How It Works (LangChain Architecture)

```
User Code
    ↓
PromptTemplate  ←  focus_areas, language
    ↓
LLMChain  →  ChatAnthropic / ChatOpenAI
    ↓
Raw JSON Output
    ↓
PydanticOutputParser + custom _parse_output()
    ↓
Structured Review Result
```

**Key LangChain components used:**
- `PromptTemplate` — structured prompt with variables
- `LLMChain` — chains prompt + LLM together
- `PydanticOutputParser` — enforces JSON schema on LLM output
- `ChatAnthropic` / `ChatOpenAI` — provider-agnostic LLM interface

---

## 🌍 Supported Languages
Python, JavaScript, TypeScript, Java, C++, Go, Rust, Ruby, PHP

## 🔑 API Key Setup
The bot auto-selects the provider based on which key is present:
1. **`ANTHROPIC_API_KEY`** → Uses Claude 3.5 Sonnet (recommended)
2. **`OPENAI_API_KEY`** → Falls back to GPT-4 Turbo

---

## 📚 Phase 6 Learning Objectives Covered
| Concept | Where Used |
|---------|-----------|
| LangChain Chains | `LLMChain` in `code_reviewer.py` |
| Prompt Engineering | `REVIEW_PROMPT` template |
| Output Parsing | `PydanticOutputParser` |
| FastAPI REST API | `app.py` |
| Async Python | `async def review()` |
| Provider Abstraction | Auto-selects Anthropic vs OpenAI |
| Testing with Mocks | `tests/test_reviewer.py` |
| CLI Tools | `cli.py` with argparse |
