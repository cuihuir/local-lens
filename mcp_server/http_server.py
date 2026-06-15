"""MiniCPM-V MCP server over Streamable HTTP for systemd autostart."""

import os

from mcp_server.server import mcp


def main() -> None:
    mcp.settings.host = os.environ.get("MINICPM_MCP_HOST", "127.0.0.1")
    mcp.settings.port = int(os.environ.get("MINICPM_MCP_PORT", "8765"))
    mcp.settings.streamable_http_path = os.environ.get("MINICPM_MCP_PATH", "/mcp")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
