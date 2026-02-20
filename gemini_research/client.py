"""Core Gemini client with Google Search grounding, cache, and rate limiting."""

import google.generativeai as genai

from . import cache, rate_limiter
from .config import get_api_key, get_config
from .prompts import get_prompt


def research(
    query: str,
    mode: str = "general",
    use_grounding: bool = True,
    skip_cache: bool = False,
) -> dict:
    """
    Send a research query to Gemini with optional Google Search grounding.

    Returns dict with: result, model, cached, usage (tokens in/out).
    """
    config = get_config()
    model_name = config["model"]
    ttl = config["cache_ttl_hours"]
    daily_limit = config["daily_limit"]

    # Check cache first
    if not skip_cache:
        cached = cache.get(mode, query, ttl)
        if cached:
            return {
                "result": cached["result"],
                "model": cached.get("model", model_name),
                "cached": True,
                "usage": {"input_tokens": 0, "output_tokens": 0},
            }

    # Rate limit check
    allowed, used, limit = rate_limiter.check(daily_limit)
    if not allowed:
        return {
            "result": f"[RATE LIMITED] {used}/{limit} requests used today. Resets tomorrow.",
            "model": model_name,
            "cached": False,
            "usage": {"input_tokens": 0, "output_tokens": 0},
        }

    # Configure API
    api_key = get_api_key()
    genai.configure(api_key=api_key)

    system_prompt = get_prompt(mode)

    # Build tools list for grounding (google_search for 2.5+, dict fallback for old SDK)
    tools = None
    if use_grounding:
        try:
            tools = [genai.protos.Tool({"google_search": {}})]
        except (AttributeError, TypeError, ValueError):
            tools = None

    # Call Gemini
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system_prompt,
        tools=tools,
    )

    try:
        response = model.generate_content(query)
    except Exception as e:
        err = str(e)
        if "429" in err or "ResourceExhausted" in err:
            return {
                "result": f"[QUOTA EXCEEDED] Gemini API quota exhausted. Check https://ai.dev/rate-limit\nRetry in ~30s or check that your free tier is active.",
                "model": model_name,
                "cached": False,
                "usage": {"input_tokens": 0, "output_tokens": 0},
            }
        raise

    rate_limiter.increment()

    # Extract text
    result_text = response.text if response.text else "[No response from Gemini]"

    # Extract token usage
    usage = {"input_tokens": 0, "output_tokens": 0}
    try:
        um = response.usage_metadata
        usage["input_tokens"] = getattr(um, "prompt_token_count", 0)
        usage["output_tokens"] = getattr(um, "candidates_token_count", 0)
    except AttributeError:
        pass

    # Cache the result
    cache.put(mode, query, result_text, model_name)

    return {
        "result": result_text,
        "model": model_name,
        "cached": False,
        "usage": usage,
    }
