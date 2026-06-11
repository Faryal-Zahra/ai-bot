#!/usr/bin/env bash
# setup.sh — Clean install for AI Code Review Bot
# Run: bash setup.sh

set -e

echo "🤖 AI Code Review Bot — Setup"
echo "──────────────────────────────"

# 1. Create venv if not inside one
if [[ -z "$VIRTUAL_ENV" ]]; then
  echo "📦 Creating virtual environment..."
  python3 -m venv venv
  source venv/bin/activate
  echo "✅ venv activated"
else
  echo "✅ Already in venv: $VIRTUAL_ENV"
fi

# 2. Upgrade pip
pip install --upgrade pip --quiet

# 3. Install LangChain ecosystem first (let pip resolve providers)
echo "📥 Installing LangChain ecosystem..."
pip install "langchain>=0.3.0,<0.4.0" \
            "langchain-openai>=0.3.0,<0.4.0" \
            "langchain-anthropic>=0.3.0,<0.4.0" \
            --quiet

# 4. Install rest of dependencies
echo "📥 Installing remaining dependencies..."
pip install "fastapi==0.115.5" \
            "uvicorn[standard]==0.32.1" \
            "pydantic==2.10.3" \
            "python-dotenv==1.0.1" \
            "httpx>=0.27.0,<1.0.0" \
            "pytest==8.3.4" \
            "pytest-asyncio==0.24.0" \
            --quiet

# 5. Show what was resolved
echo ""
echo "✅ Installed versions:"
pip show langchain langchain-core langchain-openai langchain-anthropic openai anthropic \
  | grep -E "^Name:|^Version:" | paste - -

# 6. Check for .env
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo ""
  echo "⚠️  Created .env from template."
  echo "    → Edit .env and add your ANTHROPIC_API_KEY or OPENAI_API_KEY"
fi

echo ""
echo "🚀 Ready! Start the server with:"
echo "   cd backend && uvicorn app:app --reload"
echo ""
echo "🧪 Run tests with:"
echo "   pytest tests/ -v"
