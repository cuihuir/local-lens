# MiniCPM Gradio UI Design

## Goal

Add a simple local web page for image description, OCR, and image question answering with the existing MiniCPM-V model.

## Approach

Use Gradio as the frontend. Add `web_ui.py` at the project root and reuse `mcp_server.server._ask` so the UI and MCP server share the same model loading and image validation behavior.

## Interface

The page has one image upload, a mode selector, an optional question field, a max token control, and a text answer area. Modes are `Describe image`, `OCR`, and `Ask question`.

## Runtime

The page runs manually on `127.0.0.1:7860` with `/home/tope/project/local_mo/venv-tf/bin/python web_ui.py`. It is not installed as an autostart service.

## Verification

Unit tests cover prompt selection and error handling without loading the model. Manual smoke verification starts the Gradio server and confirms the HTTP page responds.
