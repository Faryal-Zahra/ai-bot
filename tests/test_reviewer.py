"""
Tests for AI Code Review Bot
Run: pytest tests/ -v
"""

import pytest
import asyncio
import sys
import os
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))


# ─── Sample Code Fixtures ─────────────────────────────────────────────────────

BUGGY_PYTHON = """
def divide(a, b):
    return a / b  # Bug: no zero division check

def get_user(users, id):
    for u in users:
        if u['id'] == id:
            return u
    # Bug: no return if not found

class DataProcessor:
    def __init__(self):
        self.password = "admin123"  # Security: hardcoded credential
    
    def process(self, data):
        result = []
        for i in range(len(data)):  # Style: use enumerate
            result.append(data[i] * 2)
        return result
"""

CLEAN_PYTHON = """
def calculate_average(numbers: list[float]) -> float:
    \"\"\"Calculate the average of a list of numbers.\"\"\"
    if not numbers:
        raise ValueError("Cannot calculate average of empty list")
    return sum(numbers) / len(numbers)


def find_user(users: list[dict], user_id: int) -> dict | None:
    \"\"\"Find a user by ID, returns None if not found.\"\"\"
    return next((u for u in users if u['id'] == user_id), None)
"""

JAVASCRIPT_CODE = """
async function fetchUser(id) {
    const response = await fetch('/api/users/' + id);
    const data = response.json();  // Bug: missing await
    return data;
}

function processItems(items) {
    var result = [];  // Style: use const/let
    for (var i = 0; i < items.length; i++) {
        result.push(items[i] * 2);
    }
    return result;
}
"""


# ─── Mock Response ────────────────────────────────────────────────────────────

MOCK_REVIEW_RESPONSE = """{
    "summary": "Code has several issues including a security vulnerability and a bug.",
    "issues": [
        {
            "severity": "critical",
            "category": "security",
            "line_hint": "self.password = \\"admin123\\"",
            "description": "Hardcoded credentials found in source code.",
            "fix": "Use environment variables or a secrets manager."
        },
        {
            "severity": "warning",
            "category": "bug",
            "line_hint": "return a / b",
            "description": "No check for division by zero.",
            "fix": "Add a check: if b == 0: raise ValueError('Division by zero')"
        },
        {
            "severity": "info",
            "category": "style",
            "line_hint": "for i in range(len(data))",
            "description": "Use enumerate instead of range(len(...)).",
            "fix": "for i, item in enumerate(data):"
        }
    ],
    "suggestions": [
        "Add type hints to all functions.",
        "Write docstrings for all public methods.",
        "Consider using environment variables for configuration."
    ],
    "score": 45,
    "improved_code": null
}"""


# ─── Unit Tests ───────────────────────────────────────────────────────────────

class TestCodeReviewer:

    def test_parse_valid_json(self):
        """Test that valid JSON output is parsed correctly."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)
            result = reviewer._parse_output(MOCK_REVIEW_RESPONSE)

        assert result["score"] == 45
        assert len(result["issues"]) == 3
        assert result["issues"][0]["severity"] == "critical"
        assert result["issues"][0]["category"] == "security"
        assert len(result["suggestions"]) == 3
        assert "Hardcoded credentials" in result["issues"][0]["description"]

    def test_parse_json_with_markdown_fences(self):
        """Test that markdown code fences are stripped before parsing."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)
            wrapped = f"```json\n{MOCK_REVIEW_RESPONSE}\n```"
            result = reviewer._parse_output(wrapped)

        assert result["score"] == 45

    def test_score_clamped(self):
        """Test that scores outside 0-100 are clamped."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)

        over = '{"summary":"x","issues":[],"suggestions":[],"score":150,"improved_code":null}'
        under = '{"summary":"x","issues":[],"suggestions":[],"score":-10,"improved_code":null}'

        assert reviewer._parse_output(over)["score"] == 100
        assert reviewer._parse_output(under)["score"] == 0

    def test_parse_invalid_json_raises(self):
        """Test that unparseable output raises ValueError."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)

        with pytest.raises((ValueError, Exception)):
            reviewer._parse_output("This is not JSON at all, just plain text.")

    @pytest.mark.asyncio
    async def test_review_calls_chain(self):
        """Test that review() calls the LangChain chain and returns parsed output."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)
            reviewer.chain = MagicMock()
            reviewer.chain.arun = AsyncMock(return_value=MOCK_REVIEW_RESPONSE)
            reviewer.parser = MagicMock()
            reviewer.parser.get_format_instructions.return_value = ""

        result = await reviewer.review(
            code=BUGGY_PYTHON,
            language="python",
            focus_areas=["bugs", "security"]
        )

        reviewer.chain.arun.assert_called_once()
        assert result["score"] == 45
        assert len(result["issues"]) == 3


# ─── Integration-style Tests (no real API calls) ──────────────────────────────

class TestReviewOutput:

    def test_clean_code_scores_higher(self):
        """Clean code JSON mock should score higher than buggy code."""
        clean_response = """{
            "summary": "Well-written, clean code with proper error handling.",
            "issues": [],
            "suggestions": ["Add unit tests."],
            "score": 92,
            "improved_code": null
        }"""

        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)
            result = reviewer._parse_output(clean_response)

        assert result["score"] >= 85
        assert len(result["issues"]) == 0

    def test_issue_fields_present(self):
        """All issues should have required fields."""
        from code_reviewer import CodeReviewer
        with patch.object(CodeReviewer, '__init__', lambda self: None):
            reviewer = CodeReviewer.__new__(CodeReviewer)
            result = reviewer._parse_output(MOCK_REVIEW_RESPONSE)

        for issue in result["issues"]:
            assert "severity" in issue
            assert "category" in issue
            assert "description" in issue
            assert "fix" in issue
            assert issue["severity"] in ("critical", "warning", "info")


# ─── API Endpoint Tests ───────────────────────────────────────────────────────

class TestAPIEndpoints:

    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "app",
            Path(__file__).parent.parent / "backend" / "app.py"
        )
        # Mock the CodeReviewer so no real API key needed
        with patch("code_reviewer.CodeReviewer") as MockReviewer:
            mock_instance = AsyncMock()
            mock_instance.review.return_value = {
                "summary": "Test summary",
                "issues": [],
                "suggestions": ["Write tests"],
                "score": 80,
                "improved_code": None
            }
            MockReviewer.return_value = mock_instance

            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            client = TestClient(mod.app)
            yield client

    def test_health_endpoint(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"

    def test_root_endpoint(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "message" in resp.json()

    def test_languages_endpoint(self, client):
        resp = client.get("/languages")
        assert resp.status_code == 200
        assert "python" in resp.json()["languages"]
        assert "javascript" in resp.json()["languages"]

    def test_review_empty_code_rejected(self, client):
        resp = client.post("/review", json={"code": "", "language": "python"})
        assert resp.status_code == 400

    def test_review_too_long_rejected(self, client):
        resp = client.post("/review", json={"code": "x" * 10001, "language": "python"})
        assert resp.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
