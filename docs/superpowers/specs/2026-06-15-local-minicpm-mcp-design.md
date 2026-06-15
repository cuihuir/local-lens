# Local MiniCPM MCP Design

## Goal

Build the existing MiniCPM-V MCP server into a working local service that Codex, Claude, and other MCP-capable agents can launch from global configuration.

## Architecture

Use the existing stdio MCP server in `mcp_server/server.py`. Keep model loading lazy so agents can list tools without immediately loading the model. Use the Transformers backend and store model files under `/home/tope/project/local_mo/models/MiniCPM-V-4.6`.

## Components

- `mcp_server/server.py` exposes `describe_image`, `ocr_image`, and `ask_about_image` tools.
- `/home/tope/project/local_mo/venv-tf` contains Python runtime dependencies.
- `/home/tope/project/local_mo/models/MiniCPM-V-4.6` contains the Hugging Face model snapshot.
- Global Codex and Claude MCP config launch the server with `PYTHONPATH=/home/tope/project/local_mo`.

## Verification

Run unit tests for path and image validation, then run an MCP protocol smoke test that launches the server, lists tools, and calls a vision tool against a generated local image.

## Notes

The current directory is not a valid git repository, so this spec is written without a commit.
