# gemini-research

**Save ~95% of Claude Code research tokens** by delegating web searches to Gemini's free API.

Every `WebSearch`/`WebFetch` in Claude Code consumes 5,000–20,000 context tokens. This tool routes research queries through Gemini (250 free requests/day) and returns concise answers (~200–400 tokens).

## Quick Start

```bash
# Install
git clone https://github.com/MichaelGagnon13/gemini-research.git
cd gemini-research
pip3 install --user -e .

# Setup API key (free at https://aistudio.google.com/apikey)
gemini-research --setup

# Use it
gemini-research "latest stable Tauri v2 release"
```

## Features

- **Google Search grounding** — Gemini searches the web for you, returns up-to-date info
- **4 research modes** — `general`, `versions`, `github`, `deps`
- **File cache** with configurable TTL (default 4h)
- **Rate limiter** — tracks the 250 req/day free tier
- **MCP server** — integrates directly into Claude Code as 3 tools
- **CLI** — use from terminal or Claude Code's Bash tool

## CLI Usage

```bash
# General research
gemini-research "What is the latest Python version?"

# Check package versions
gemini-research -m versions "React, Vue, Svelte, Tauri"

# Verify a GitHub repo
gemini-research -m github "anthropics/claude-code"

# Check dependency compatibility
gemini-research -m deps "Is React 19 compatible with Next.js 14?"

# JSON output (for scripts)
gemini-research --json "latest Go version"

# Skip cache
gemini-research --no-cache "breaking news today"

# Without Google Search grounding
gemini-research --no-grounding "explain SOLID principles"

# Check usage
gemini-research --status
```

## MCP Integration (Claude Code)

Add to your `.claude.json` (under your project's `mcpServers`):

```json
{
  "gemini-research": {
    "type": "stdio",
    "command": "python3",
    "args": ["/path/to/gemini-research/mcp_server/server.py"]
  }
}
```

After restarting Claude Code, you get 3 MCP tools:

| Tool | Description |
|------|-------------|
| `research` | General research with mode selection |
| `check_versions` | Package version lookup |
| `verify_github_repo` | Repo existence + stats |

## How It Works

```
Claude Code                    gemini-research              Gemini API
    │                               │                           │
    ├── MCP tool call ──────────►   │                           │
    │   (query + mode)              ├── check cache             │
    │                               ├── check rate limit        │
    │                               ├── build prompt            │
    │                               ├── API call ───────────►   │
    │                               │   (with grounding)        ├── Google Search
    │                               │                           ├── synthesize
    │                               │◄── concise response ──────┤
    │◄── ~300 tokens ──────────────┤   (cache result)           │
    │                               │                           │
```

**Before**: WebSearch → 10,000+ raw tokens in context
**After**: MCP tool → ~300 focused tokens in context

## Configuration

Config file: `~/.config/gemini-research/config.json`

```json
{
  "api_key": "your_key_here",
  "model": "gemini-2.0-flash",
  "cache_ttl_hours": 4,
  "daily_limit": 250
}
```

Environment variable `GEMINI_API_KEY` takes priority over config file.

## Requirements

- Python 3.10+
- `google-generativeai` (installed automatically)
- `mcp` (for MCP server, optional)
- Free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

## License

MIT

---

# gemini-research (FR)

**Économisez ~95% des tokens de recherche Claude Code** en déléguant les recherches web à l'API gratuite de Gemini.

Chaque `WebSearch`/`WebFetch` dans Claude Code consomme 5 000 à 20 000 tokens. Cet outil route les requêtes via Gemini (250 requêtes gratuites/jour) et retourne des réponses concises (~200-400 tokens).

### Installation rapide

```bash
git clone https://github.com/MichaelGagnon13/gemini-research.git
cd gemini-research
pip3 install --user -e .
gemini-research --setup   # Clé API gratuite: https://aistudio.google.com/apikey
```

### Intégration MCP Claude Code

Ajoutez dans votre `.claude.json` (sous `mcpServers` de votre projet) :

```json
{
  "gemini-research": {
    "type": "stdio",
    "command": "python3",
    "args": ["/chemin/vers/gemini-research/mcp_server/server.py"]
  }
}
```
