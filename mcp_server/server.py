#!/usr/bin/env python3
"""
gemini-research MCP Server — stdio transport
Exposes 3 tools: research, check_versions, verify_github_repo
"""

import asyncio
import json
import sys
import os

# Ensure parent package is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def main():
    """Run MCP server for gemini-research."""
    try:
        import mcp.types as types
        from mcp.server import NotificationOptions, Server
        from mcp.server.models import InitializationOptions
    except ImportError:
        sys.exit(1)

    server = Server("gemini-research")

    @server.list_tools()
    async def handle_list_tools() -> list[types.Tool]:
        return [
            types.Tool(
                name="research",
                description=(
                    "Research a topic using Gemini with Google Search grounding. "
                    "Returns concise results (~200 words). Modes: general, versions, github, deps."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The research query",
                        },
                        "mode": {
                            "type": "string",
                            "description": "Research mode",
                            "enum": ["general", "versions", "github", "deps"],
                            "default": "general",
                        },
                        "no_grounding": {
                            "type": "boolean",
                            "description": "Disable Google Search grounding",
                            "default": False,
                        },
                    },
                    "required": ["query"],
                },
            ),
            types.Tool(
                name="check_versions",
                description=(
                    "Check latest versions of packages/frameworks. "
                    "Returns: package: version (date) format."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "packages": {
                            "type": "string",
                            "description": "Comma-separated package names (e.g. 'React, Vue, Svelte')",
                        },
                    },
                    "required": ["packages"],
                },
            ),
            types.Tool(
                name="verify_github_repo",
                description=(
                    "Verify a GitHub repo exists and get stats. "
                    "Returns: exists, stars, language, license, description."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "repo": {
                            "type": "string",
                            "description": "GitHub repo in owner/name format (e.g. 'anthropics/claude-code')",
                        },
                    },
                    "required": ["repo"],
                },
            ),
        ]

    @server.call_tool()
    async def handle_call_tool(
        name: str, arguments: dict | None
    ) -> list[types.TextContent]:
        args = arguments or {}

        try:
            from gemini_research.client import research as do_research

            if name == "research":
                result = do_research(
                    query=args["query"],
                    mode=args.get("mode", "general"),
                    use_grounding=not args.get("no_grounding", False),
                )
            elif name == "check_versions":
                result = do_research(
                    query=f"Latest stable versions of: {args['packages']}",
                    mode="versions",
                    use_grounding=True,
                )
            elif name == "verify_github_repo":
                result = do_research(
                    query=f"GitHub repository {args['repo']} — does it exist, stars, language, license, description, latest release",
                    mode="github",
                    use_grounding=True,
                )
            else:
                return [types.TextContent(type="text", text=f"Unknown tool: {name}")]

            # Format output
            prefix = "[cached] " if result["cached"] else ""
            tokens = result["usage"]
            meta = f"\n---\nmodel: {result['model']} | tokens: {tokens['input_tokens']}in/{tokens['output_tokens']}out"
            if result["cached"]:
                meta = ""

            return [types.TextContent(
                type="text",
                text=f"{prefix}{result['result']}{meta}",
            )]

        except Exception as e:
            return [types.TextContent(
                type="text",
                text=f"Error: {e}",
            )]

    # Run stdio server
    import mcp.server.stdio
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="gemini-research",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
