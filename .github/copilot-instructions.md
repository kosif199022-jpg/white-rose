# White Rose (GitHub Copilot)

Before any change or request, read and follow:

1. `AGENTS.md`: the project rules (Arabic). They take priority.
2. `docs/AI-AGENT-GUIDE.md`: setup, how to list, describe and run the
   capabilities, the MCP server and tests.
3. `capabilities.json`: machine-readable index of every capability.

Quick reference: `python install.py` checks the environment;
`python -m white_rose capabilities | describe <id> | plan "<goal>" | run <id> payload.json`.
The MCP server for agent mode is in `.vscode/mcp.json`. Install nothing
without the user's permission, and never call a tool that `doctor` shows as
missing.
