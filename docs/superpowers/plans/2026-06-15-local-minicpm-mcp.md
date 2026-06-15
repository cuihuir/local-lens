# Local MiniCPM MCP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a working local MiniCPM-V MCP service for Codex, Claude, and other MCP-capable agents.

**Architecture:** Reuse the existing stdio MCP server and Transformers backend. Install dependencies into `venv-tf`, download the model into `models/MiniCPM-V-4.6`, and verify through unit tests plus an MCP protocol smoke test.

**Tech Stack:** Python 3 virtualenv, `mcp.server.fastmcp.FastMCP`, Transformers, PyTorch, Pillow, Accelerate, Hugging Face Hub.

---

## File Structure

- Create: `docs/superpowers/specs/2026-06-15-local-minicpm-mcp-design.md` records the approved design.
- Create: `docs/superpowers/plans/2026-06-15-local-minicpm-mcp.md` records this execution plan.
- Create: `venv-tf/` as the local Python environment.
- Create: `models/MiniCPM-V-4.6/` as the local model snapshot.
- Modify only if verification fails: `mcp_server/server.py` and related tests.

### Task 1: Environment

- [ ] Create `/home/tope/project/local_mo/venv-tf` with the system Python.
- [ ] Upgrade `pip`, `setuptools`, and `wheel` inside the virtualenv.
- [ ] Install runtime dependencies: `mcp`, `transformers`, `accelerate`, `pillow`, `huggingface_hub`, `pytest`, and a PyTorch build compatible with the machine.
- [ ] Verify imports for `mcp`, `transformers`, `torch`, and `PIL`.

### Task 2: Model Snapshot

- [ ] Download `openbmb/MiniCPM-V-4_6` from Hugging Face into `/home/tope/project/local_mo/models/MiniCPM-V-4.6`.
- [ ] Verify `config.json`, `tokenizer.json`, and model weight files exist.
- [ ] If model weight filenames differ from the existing validation helper, adjust validation with a failing test first.

### Task 3: MCP Verification

- [ ] Run `venv-tf/bin/python -m pytest tests/test_server_validation.py -q`.
- [ ] Run a lightweight import check that loads `mcp_server.server` without loading model weights.
- [ ] Run an MCP client smoke test to list the three tools.
- [ ] Generate a local test image and call one vision tool through MCP.

### Task 4: Agent Config Check

- [ ] Confirm `/home/tope/.codex/config.toml` points to `venv-tf/bin/python` and `mcp_server/server.py`.
- [ ] Confirm Claude MCP JSON config points to the same command.
- [ ] Report the exact server name and tools available to agents.

## Self-Review

This plan covers environment creation, model download, MCP verification, and agent configuration. No behavior changes are planned unless verification exposes an incompatibility.
