"""CLI entry point: gemini-research "query" [-m mode] [--json] [--setup] [--status]"""

import argparse
import json
import sys
from pathlib import Path

from .client import research
from .config import save_config, get_api_key
from . import rate_limiter, __version__


LAST_RESULT_FILE = Path("/tmp/gemini_research_last.txt")


def setup_interactive() -> None:
    """Interactive API key setup."""
    print("gemini-research setup")
    print("Get a free API key at: https://aistudio.google.com/apikey")
    print()
    key = input("Paste your GEMINI_API_KEY: ").strip()
    if not key:
        print("No key provided. Aborting.")
        sys.exit(1)
    save_config(api_key=key)
    print("Key saved to ~/.config/gemini-research/config.json")

    # Quick validation
    try:
        from google import genai
        client = genai.Client(api_key=key)
        resp = client.models.generate_content(
            model="gemini-2.5-flash", contents="Say OK"
        )
        print(f"Validation: {resp.text.strip()}")
    except Exception as e:
        print(f"Warning: validation failed ({e}). Check your key.")


def show_status() -> None:
    """Show rate limit status."""
    s = rate_limiter.status()
    print(f"Date:      {s['date']}")
    print(f"Used:      {s['used']}/{s['limit']}")
    print(f"Remaining: {s['remaining']}")
    print(f"Usage:     {s['percent']}%")
    if s["warning"]:
        print("WARNING: approaching daily limit!")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="gemini-research",
        description="Delegate web research to Gemini — save Claude Code tokens.",
    )
    parser.add_argument("query", nargs="?", help="Research query")
    parser.add_argument(
        "-m", "--mode",
        choices=["general", "versions", "github", "deps"],
        default="general",
        help="Research mode (default: general)",
    )
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument(
        "--no-grounding", action="store_true",
        help="Disable Google Search grounding",
    )
    parser.add_argument("--no-cache", action="store_true", help="Skip cache")
    parser.add_argument("--setup", action="store_true", help="Configure API key")
    parser.add_argument("--status", action="store_true", help="Show rate limit status")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    args = parser.parse_args()

    if args.setup:
        setup_interactive()
        return

    if args.status:
        show_status()
        return

    if not args.query:
        parser.print_help()
        sys.exit(1)

    try:
        result = research(
            query=args.query,
            mode=args.mode,
            use_grounding=not args.no_grounding,
            skip_cache=args.no_cache,
        )
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        output = json.dumps(result, indent=2, ensure_ascii=False)
        print(output)
    else:
        if result["cached"]:
            print("[cached]", end=" ")
        print(result["result"])

    # Always write last result for easy retrieval
    try:
        LAST_RESULT_FILE.write_text(
            result["result"] if not args.json else json.dumps(result, indent=2, ensure_ascii=False)
        )
    except OSError:
        pass


if __name__ == "__main__":
    main()
