#!/bin/bash
# gemini-research — quick install script
set -e

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing gemini-research..."

# Install in editable mode (user)
# Try standard install first, fall back to no-isolation if offline
pip3 install --user -e "$REPO_DIR" 2>/dev/null || \
pip3 install --user --break-system-packages -e "$REPO_DIR" 2>/dev/null || \
pip3 install --user --break-system-packages --no-build-isolation --no-deps -e "$REPO_DIR"

# Verify CLI is available
if command -v gemini-research &>/dev/null; then
    echo "CLI installed: $(which gemini-research)"
else
    # Fallback: symlink to ~/bin/
    mkdir -p "$HOME/bin"
    SCRIPT=$(python3 -c "import sysconfig; print(sysconfig.get_path('scripts', 'posix_user'))")/gemini-research
    if [ -f "$SCRIPT" ]; then
        ln -sf "$SCRIPT" "$HOME/bin/gemini-research"
        echo "CLI symlinked to ~/bin/gemini-research"
    else
        echo "Warning: CLI not found in PATH. Add ~/.local/bin to PATH."
    fi
fi

echo ""
echo "Next steps:"
echo "  1. Get a free API key: https://aistudio.google.com/apikey"
echo "  2. Run: gemini-research --setup"
echo "  3. Test: gemini-research 'latest Python version'"
echo ""
echo "For Claude Code MCP integration, add to .claude.json:"
echo '  "gemini-research": {'
echo '    "type": "stdio",'
echo '    "command": "python3",'
echo "    \"args\": [\"$REPO_DIR/mcp_server/server.py\"]"
echo '  }'
