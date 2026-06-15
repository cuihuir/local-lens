# Global MiniCPM MCP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make this MiniCPM-V project a stable global MCP server available to Codex, Claude, and other agents using local global MCP config.

**Architecture:** Keep the server as a stdio MCP process with lazy model loading so idle startup is cheap. Use the tested Transformers environment (`venv-tf`) as the default backend because it produced correct image description and OCR results, while the llama.cpp backend failed both sample quality checks. Add validation and clear tool errors without loading the model for invalid inputs.

**Tech Stack:** Python 3.12 virtualenv at `/home/tope/project/local_mo/venv-tf`, `mcp.server.fastmcp.FastMCP`, Transformers, PyTorch, Pillow, Codex TOML config, Claude JSON config.

---

## File Structure

- Modify `mcp_server/server.py`: add model directory validation, image path validation, image load error handling, and optional `max_tokens` plumbing while preserving existing tool names.
- Create `tests/test_server_validation.py`: unit tests for path validation and invalid image handling without loading the model.
- Modify `/home/tope/.codex/config.toml`: point `mcp_servers.minicpm-vision.command` to `venv-tf/bin/python`.
- Modify `/home/tope/.claude/settings.json`: add global `minicpm-vision` MCP entry.
- Modify `/home/tope/.claude/claude_desktop_config.json`: add global `minicpm-vision` MCP entry for Claude Desktop style clients.
- Modify `.claude/settings.local.json`: update local permission from `venv/bin/python` to `venv-tf/bin/python`.

### Task 1: Server Validation Tests

**Files:**
- Create: `tests/test_server_validation.py`
- Modify: none

- [ ] **Step 1: Write failing tests**

```python
from pathlib import Path

import pytest
from PIL import Image

from mcp_server import server


def test_resolve_image_path_requires_absolute_path():
    with pytest.raises(ValueError, match="absolute"):
        server.resolve_image_path("relative.png")


def test_resolve_image_path_requires_existing_file(tmp_path):
    missing = tmp_path / "missing.png"

    with pytest.raises(FileNotFoundError, match="Image file does not exist"):
        server.resolve_image_path(str(missing.resolve()))


def test_resolve_image_path_rejects_directories(tmp_path):
    with pytest.raises(ValueError, match="not a file"):
        server.resolve_image_path(str(tmp_path.resolve()))


def test_load_rgb_image_converts_valid_image(tmp_path):
    image_path = tmp_path / "sample.png"
    Image.new("RGBA", (2, 2), (255, 0, 0, 128)).save(image_path)

    image = server.load_rgb_image(str(image_path.resolve()))

    assert image.mode == "RGB"
    assert image.size == (2, 2)


def test_load_rgb_image_reports_invalid_image(tmp_path):
    image_path = tmp_path / "broken.png"
    image_path.write_text("not an image", encoding="utf-8")

    with pytest.raises(ValueError, match="Could not open image"):
        server.load_rgb_image(str(image_path.resolve()))
```

- [ ] **Step 2: Run tests to verify they fail because helpers do not exist**

Run: `/home/tope/project/local_mo/venv-tf/bin/python -m pytest tests/test_server_validation.py -q`

Expected: FAIL with `AttributeError: module 'mcp_server.server' has no attribute 'resolve_image_path'`.

### Task 2: Server Hardening

**Files:**
- Modify: `mcp_server/server.py`
- Test: `tests/test_server_validation.py`

- [ ] **Step 1: Implement minimal validation helpers**

Add helpers `resolve_image_path`, `load_rgb_image`, and `validate_model_dir`. Call `validate_model_dir()` inside `get_model()` before loading Transformers. Call `load_rgb_image()` inside `_ask()` before building messages.

- [ ] **Step 2: Run tests to verify pass**

Run: `/home/tope/project/local_mo/venv-tf/bin/python -m pytest tests/test_server_validation.py -q`

Expected: all tests pass.

- [ ] **Step 3: Verify server import is still light**

Run: `/home/tope/project/local_mo/venv-tf/bin/python - <<'PY'
from mcp_server.server import MODEL_DIR, mcp
print(getattr(mcp, 'name', None))
print(MODEL_DIR.exists())
PY`

Expected: prints `minicpm-vision` and `True`, without loading model weights.

### Task 3: Global MCP Configuration

**Files:**
- Modify: `/home/tope/.codex/config.toml`
- Modify: `/home/tope/.claude/settings.json`
- Modify: `/home/tope/.claude/claude_desktop_config.json`
- Modify: `.claude/settings.local.json`

- [ ] **Step 1: Update Codex command**

Set `/home/tope/.codex/config.toml`:

```toml
[mcp_servers.minicpm-vision]
command = "/home/tope/project/local_mo/venv-tf/bin/python"
args = ["/home/tope/project/local_mo/mcp_server/server.py"]
env = { PYTHONPATH = "/home/tope/project/local_mo" }
```

- [ ] **Step 2: Add Claude global command**

Add matching `minicpm-vision` entries under `mcpServers` in both Claude JSON config files.

- [ ] **Step 3: Update local Claude permission**

Replace the old `venv/bin/python` permission with `venv-tf/bin/python`.

### Task 4: Verification

**Files:**
- No production changes.

- [ ] **Step 1: Run unit tests**

Run: `/home/tope/project/local_mo/venv-tf/bin/python -m pytest tests/test_server_validation.py -q`

Expected: all tests pass.

- [ ] **Step 2: Run MCP protocol smoke test**

Use the MCP client library to launch `/home/tope/project/local_mo/mcp_server/server.py` with `venv-tf/bin/python`, list tools, and call `ocr_image` on `/home/tope/project/local_mo/test_text.png`.

Expected: tools include `describe_image`, `ocr_image`, and `ask_about_image`; OCR result includes `HELLO WORLD`, `1234567890`, and `MiniCPM Test`.

- [ ] **Step 3: Dispatch a Claude subagent for agent-level MCP test**

Ask the subagent to use the configured `minicpm-vision` MCP server to OCR `/home/tope/project/local_mo/test_text.png` and report the result.

Expected: the subagent reports a successful MCP call and the expected OCR text.
