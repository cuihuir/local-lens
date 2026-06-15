# MiniCPM MCP Autostart

The stdio MCP server remains available at `mcp_server/server.py` for agents that launch MCP servers on demand.

A persistent Streamable HTTP MCP server is installed as a systemd user service:

- Service: `minicpm-vision-mcp.service`
- Unit file: `/home/tope/.config/systemd/user/minicpm-vision-mcp.service`
- URL: `http://127.0.0.1:8765/mcp`
- Entry point: `mcp_server/http_server.py`
- Runtime: `/home/tope/project/local_mo/venv-tf/bin/python`

Useful commands:

```bash
systemctl --user status minicpm-vision-mcp.service --no-pager
systemctl --user restart minicpm-vision-mcp.service
journalctl --user -u minicpm-vision-mcp.service -f
```

User linger is enabled with `loginctl enable-linger tope`, so the user service can start at boot without waiting for an interactive login.

The model is still loaded lazily. Starting the service opens the MCP HTTP endpoint, but GPU memory is consumed only after a vision tool is called.
