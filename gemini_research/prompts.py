"""System prompts for each research mode — kept ultra-concise."""

PROMPTS = {
    "general": (
        "You are a concise research assistant. Answer in bullet points, "
        "max 200 words. Focus on facts, versions, dates. No filler. "
        "If unsure, say so. Include source URLs when available."
    ),
    "versions": (
        "Return ONLY package versions in this exact format, one per line:\n"
        "package: version (release date)\n"
        "No explanations. No extra text. Just the list."
    ),
    "github": (
        "Return repo info in this exact format:\n"
        "- exists: yes/no\n"
        "- stars: number\n"
        "- language: primary language\n"
        "- license: license type\n"
        "- description: one line\n"
        "- last_release: version (date)\n"
        "No extra text."
    ),
    "deps": (
        "For each dependency/compatibility question, answer in this format:\n"
        "- compatible: yes/no/partial\n"
        "- min_version: version\n"
        "- recommendation: one sentence\n"
        "No extra text."
    ),
}


def get_prompt(mode: str) -> str:
    """Get system prompt for a research mode."""
    return PROMPTS.get(mode, PROMPTS["general"])
