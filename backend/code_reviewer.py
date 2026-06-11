"""
AI Code Reviewer - LangChain-powered analysis engine
Uses langchain-core directly to avoid version mismatch issues.
"""

import json
import re
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableSequence
from pydantic import BaseModel, Field
from typing import Optional
import os


# ─── Prompt ───────────────────────────────────────────────────────────────────

REVIEW_PROMPT = PromptTemplate(
    input_variables=["language", "focus_areas", "code"],
    template="""You are a senior software engineer performing a thorough code review.

Language: {language}
Focus Areas: {focus_areas}

Code to Review:
```{language}
{code}
```

Analyze this code and respond with ONLY a valid JSON object — no markdown fences, no extra text.

JSON schema:
{{
  "summary": "Overall code quality summary",
  "issues": [
    {{
      "severity": "critical|warning|info",
      "category": "bug|performance|security|style|maintainability",
      "line_hint": "code snippet or line with issue",
      "description": "what the issue is",
      "fix": "how to fix it"
    }}
  ],
  "suggestions": ["general suggestion 1", "general suggestion 2"],
  "score": 0-100,
  "improved_code": "rewritten code if minor fixes apply, else null"
}}

Score guide: 90-100 excellent, 70-89 good, 50-69 acceptable, 30-49 poor, 0-29 critical.
Respond with ONLY the JSON object.
"""
)


# ─── Reviewer ─────────────────────────────────────────────────────────────────

class CodeReviewer:
    def __init__(self):
        self.llm = self._init_llm()
        self.chain: RunnableSequence = REVIEW_PROMPT | self.llm | StrOutputParser()

    def _init_llm(self):
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        openai_key = os.getenv("OPENAI_API_KEY")

        if anthropic_key:
            from langchain_anthropic import ChatAnthropic
            print("✅ Using Anthropic Claude")
            return ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                anthropic_api_key=anthropic_key,
                temperature=0.1,
                max_tokens=4096
            )
        elif openai_key:
            from langchain_openai import ChatOpenAI
            print("✅ Using OpenAI GPT-4")
            return ChatOpenAI(
                model="gpt-4o",
                openai_api_key=openai_key,
                temperature=0.1,
                max_tokens=4096
            )
        else:
            raise EnvironmentError(
                "No API key found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY in your .env file."
            )

    async def review(self, code: str, language: str, focus_areas: list[str]) -> dict:
        raw = await self.chain.ainvoke({
            "language": language,
            "focus_areas": ", ".join(focus_areas),
            "code": code,
        })
        return self._parse_output(raw)

    def _parse_output(self, raw: str) -> dict:
        clean = re.sub(r"```json|```", "", raw).strip()
        try:
            data = json.loads(clean)
        except json.JSONDecodeError:
            match = re.search(r'\{.*\}', clean, re.DOTALL)
            if match:
                data = json.loads(match.group())
            else:
                raise ValueError(f"Could not parse LLM output as JSON:\n{raw[:500]}")

        return {
            "summary": data.get("summary", "No summary provided."),
            "issues": [i for i in data.get("issues", []) if isinstance(i, dict)],
            "suggestions": data.get("suggestions", []),
            "score": max(0, min(100, int(data.get("score", 50)))),
            "improved_code": data.get("improved_code"),
        }
