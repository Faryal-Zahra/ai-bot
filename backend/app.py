"""
AI Code Review Bot - Main Application
Phase 6: Mastery & Real-World Applications
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from code_reviewer import CodeReviewer
import uvicorn

app = FastAPI(
    title="AI Code Review Bot",
    description="Analyze code using LangChain and get intelligent suggestions",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

reviewer = CodeReviewer()


class CodeReviewRequest(BaseModel):
    code: str
    language: str = "python"
    focus_areas: list[str] = ["bugs", "performance", "security", "style"]


class CodeReviewResponse(BaseModel):
    summary: str
    issues: list[dict]
    suggestions: list[str]
    score: int
    improved_code: str | None = None


@app.get("/")
def root():
    return {"message": "AI Code Review Bot API is running!", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/review", response_model=CodeReviewResponse)
async def review_code(request: CodeReviewRequest):
    """
    Submit code for AI-powered review.
    Returns issues, suggestions, score, and optionally improved code.
    """
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")

    if len(request.code) > 10000:
        raise HTTPException(status_code=400, detail="Code too long (max 10,000 chars)")

    result = await reviewer.review(
        code=request.code,
        language=request.language,
        focus_areas=request.focus_areas
    )
    return result


@app.get("/languages")
def supported_languages():
    return {
        "languages": [
            "python", "javascript", "typescript", "java",
            "cpp", "go", "rust", "ruby", "php"
        ]
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
