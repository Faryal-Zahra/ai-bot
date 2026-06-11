"""
AI Code Review Bot - CLI Interface
Run: python cli.py --file mycode.py --language python
"""

import asyncio
import argparse
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))
from code_reviewer import CodeReviewer


# ─── Colors ───────────────────────────────────────────────────────────────────

class Color:
    RED     = "\033[91m"
    YELLOW  = "\033[93m"
    GREEN   = "\033[92m"
    BLUE    = "\033[94m"
    CYAN    = "\033[96m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RESET   = "\033[0m"

def c(text, *colors):
    return "".join(colors) + str(text) + Color.RESET


# ─── Severity Colors ──────────────────────────────────────────────────────────

SEVERITY_COLOR = {
    "critical": Color.RED,
    "warning":  Color.YELLOW,
    "info":     Color.CYAN,
}

CATEGORY_EMOJI = {
    "bug":             "🐛",
    "performance":     "⚡",
    "security":        "🔒",
    "style":           "✨",
    "maintainability": "🔧",
}


# ─── Display ──────────────────────────────────────────────────────────────────

def score_bar(score: int) -> str:
    filled = score // 5
    bar = "█" * filled + "░" * (20 - filled)
    color = Color.GREEN if score >= 70 else (Color.YELLOW if score >= 40 else Color.RED)
    return c(f"[{bar}] {score}/100", color, Color.BOLD)


def print_review(result: dict, filename: str = ""):
    print()
    print(c("═" * 60, Color.BOLD))
    print(c("  🤖 AI Code Review Report", Color.BOLD, Color.CYAN))
    if filename:
        print(c(f"  📄 File: {filename}", Color.DIM))
    print(c("═" * 60, Color.BOLD))

    # Score
    print(f"\n  {c('Quality Score:', Color.BOLD)} {score_bar(result['score'])}")

    # Summary
    print(f"\n  {c('Summary:', Color.BOLD)}")
    print(f"  {result['summary']}")

    # Issues
    issues = result.get("issues", [])
    if issues:
        print(f"\n  {c(f'Issues Found ({len(issues)}):', Color.BOLD)}")
        for i, issue in enumerate(issues, 1):
            sev = issue.get("severity", "info").lower()
            cat = issue.get("category", "style").lower()
            sev_color = SEVERITY_COLOR.get(sev, Color.CYAN)
            emoji = CATEGORY_EMOJI.get(cat, "📌")

            print(f"\n  {c(f'{i}.', Color.BOLD)} {emoji} "
                  f"{c(sev.upper(), sev_color, Color.BOLD)} "
                  f"{c(f'[{cat}]', Color.DIM)}")

            if issue.get("line_hint"):
                print(f"     {c('Where:', Color.BOLD)} {c(issue['line_hint'], Color.DIM)}")

            print(f"     {c('Issue:', Color.BOLD)} {issue.get('description', '')}")
            print(f"     {c('Fix:  ', Color.BOLD)} {c(issue.get('fix', ''), Color.GREEN)}")
    else:
        print(f"\n  {c('✅ No issues found!', Color.GREEN, Color.BOLD)}")

    # Suggestions
    suggestions = result.get("suggestions", [])
    if suggestions:
        print(f"\n  {c('General Suggestions:', Color.BOLD)}")
        for s in suggestions:
            print(f"  • {s}")

    # Improved code
    if result.get("improved_code"):
        print(f"\n  {c('Improved Code:', Color.BOLD, Color.GREEN)}")
        print(c("  ─" * 30, Color.DIM))
        for line in result["improved_code"].splitlines():
            print(f"  {line}")
        print(c("  ─" * 30, Color.DIM))

    print(f"\n{c('═' * 60, Color.BOLD)}\n")


# ─── Main ─────────────────────────────────────────────────────────────────────

async def main():
    parser = argparse.ArgumentParser(
        description="🤖 AI Code Review Bot - Powered by LangChain",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --file myscript.py
  python cli.py --file app.js --language javascript
  python cli.py --file server.py --focus security bugs
  echo "def foo(): pass" | python cli.py --stdin --language python
        """
    )
    parser.add_argument("--file", "-f", help="Path to code file to review")
    parser.add_argument("--stdin", "-s", action="store_true", help="Read code from stdin")
    parser.add_argument("--language", "-l", default="python",
                        help="Programming language (default: python)")
    parser.add_argument("--focus", "-F", nargs="+",
                        default=["bugs", "performance", "security", "style"],
                        help="Focus areas for review")
    args = parser.parse_args()

    # Get code
    code = ""
    filename = ""

    if args.file:
        filepath = Path(args.file)
        if not filepath.exists():
            print(c(f"Error: File '{args.file}' not found.", Color.RED))
            sys.exit(1)
        code = filepath.read_text()
        filename = filepath.name
        # Auto-detect language from extension
        ext_map = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".java": "java", ".go": "go", ".rs": "rust",
            ".rb": "ruby", ".php": "php", ".cpp": "cpp", ".cc": "cpp"
        }
        if args.language == "python" and filepath.suffix in ext_map:
            args.language = ext_map[filepath.suffix]

    elif args.stdin:
        code = sys.stdin.read()
    else:
        parser.print_help()
        sys.exit(1)

    if not code.strip():
        print(c("Error: No code provided.", Color.RED))
        sys.exit(1)

    print(c(f"\n  🔍 Analyzing {filename or 'code'} ({len(code)} chars)...", Color.CYAN))
    print(c(f"  Language: {args.language}  |  Focus: {', '.join(args.focus)}\n", Color.DIM))

    reviewer = CodeReviewer()
    result = await reviewer.review(
        code=code,
        language=args.language,
        focus_areas=args.focus
    )
    print_review(result, filename)


if __name__ == "__main__":
    asyncio.run(main())
