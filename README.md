# Local Lens

Local Lens is a local multimodal vision workspace for humans and agents. It runs small vision-language models on your own machine and exposes them through a browser UI, MCP tools, and a persistent local MCP HTTP service.

The current implementation is built around MiniCPM-V 4.6 on CUDA.

## What Works Today

- Local MiniCPM-V 4.6 inference with Hugging Face Transformers.
- CUDA-backed PyTorch runtime on NVIDIA GPUs.
- Gradio web UI for image description, OCR, and image Q&A.
- MCP stdio server for agent-launched tools.
- MCP Streamable HTTP server for persistent local agent access.
- systemd user services for boot-time startup.

Current MCP tools:

- `describe_image(image_path)`
- `ocr_image(image_path)`
- `ask_about_image(image_path, question)`

## Current Inference Engine

Local Lens currently uses:

```text
MiniCPM-V 4.6
  -> Hugging Face Transformers
  -> PyTorch CUDA
  -> NVIDIA GPU
```

It does not currently use vLLM, llama.cpp, Ollama, or TensorRT-LLM for the main service path. A legacy llama.cpp experiment script exists, but the active MCP and Gradio services use the Transformers backend.

## Repository Layout

```text
.
├── mcp_server/
│   ├── server.py          # stdio MCP tools and shared MiniCPM inference
│   └── http_server.py     # Streamable HTTP MCP entry point
├── tests/
│   ├── test_server_validation.py
│   └── test_web_ui.py
├── docs/
│   ├── minicpm-gradio-ui.md
│   └── minicpm-mcp-autostart.md
├── web_ui.py              # Gradio UI
├── run_minicpm_tf.py      # direct Transformers test script
├── run_minicpm.py         # legacy llama.cpp/GGUF experiment script
├── requirements-cuda.txt
└── PRODUCT.md
```

Model files, virtual environments, package caches, and generated samples are intentionally ignored by Git.

## Requirements

- Linux with Python 3.12.
- NVIDIA GPU and working NVIDIA driver.
- CUDA-capable PyTorch runtime.
- MiniCPM-V 4.6 model files under:

```text
models/MiniCPM-V-4.6/
```

Expected key files include:

```text
config.json
tokenizer.json
model.safetensors
```

## Setup

Create a virtual environment and install dependencies:

```bash
python3.12 -m venv venv-tf
venv-tf/bin/python -m pip install --upgrade pip setuptools wheel
uv pip install --python venv-tf/bin/python -r requirements-cuda.txt
```

Download MiniCPM-V 4.6 into `models/MiniCPM-V-4.6`:

```bash
venv-tf/bin/hf download openbmb/MiniCPM-V-4_6 --local-dir models/MiniCPM-V-4.6
```

Verify the environment:

```bash
venv-tf/bin/python -m pytest tests -q
venv-tf/bin/python -m pip check
```

## Gradio Web UI

Run the web UI:

```bash
venv-tf/bin/python web_ui.py
```

Default bind address:

```text
0.0.0.0:7860
```

Open locally:

```text
http://127.0.0.1:7860
```

Open from another LAN device with this machine's LAN IP:

```text
http://<lan-ip>:7860
```

Override bind settings with environment variables:

```bash
MINICPM_UI_HOST=127.0.0.1 MINICPM_UI_PORT=7860 venv-tf/bin/python web_ui.py
```

## MCP Servers

### Stdio MCP

Agents that launch MCP servers on demand can use:

```bash
PYTHONPATH=/path/to/local-lens venv-tf/bin/python mcp_server/server.py
```

### Streamable HTTP MCP

Run a persistent local MCP HTTP service:

```bash
PYTHONPATH=/path/to/local-lens venv-tf/bin/python mcp_server/http_server.py
```

Default endpoint:

```text
http://127.0.0.1:8765/mcp
```

The MCP HTTP service intentionally listens on localhost by default. The Gradio UI is the LAN-facing human interface.

## systemd User Services

This project can run both UI and MCP HTTP services through systemd user units.

Example services used locally:

```text
minicpm-vision-ui.service   # Gradio UI on 0.0.0.0:7860
minicpm-vision-mcp.service  # MCP HTTP on 127.0.0.1:8765
```

Useful commands:

```bash
systemctl --user status minicpm-vision-ui.service --no-pager
systemctl --user restart minicpm-vision-ui.service
journalctl --user -u minicpm-vision-ui.service -f

systemctl --user status minicpm-vision-mcp.service --no-pager
systemctl --user restart minicpm-vision-mcp.service
journalctl --user -u minicpm-vision-mcp.service -f
```

Enable user services at boot without interactive login:

```bash
loginctl enable-linger "$USER"
```

## Roadmap

### 1. Backend Abstraction

Extract the current MiniCPM-specific inference path into a backend interface:

```text
VisionBackend
- load()
- ask(image_path, prompt, max_tokens)
- describe(image_path)
- ocr(image_path)
```

This will make it easier to add more local VLMs and inference engines.

### 2. More Local Vision Models

Potential model families:

- Qwen2.5-VL / Qwen3-VL
- GLM-4V
- InternVL
- Phi Vision
- Florence-2 for captioning, OCR-like extraction, and detection tasks
- PaddleOCR or RapidOCR as specialized OCR backends

### 3. More Inference Engines

Potential engine support:

- Transformers for broad compatibility and fast iteration.
- vLLM for high-throughput serving and OpenAI-compatible APIs.
- llama.cpp for GGUF quantized models and lower-memory deployments.
- Ollama for simple local model management.
- TensorRT-LLM or ONNX/TensorRT for optimized deployment experiments.

### 4. Local Text LLMs

Add text-only local model support for Qwen, GLM, DeepSeek, Yi, Mistral, Llama, and similar models.

Planned capabilities:

- Text chat UI.
- MCP tool for local text generation.
- Optional OpenAI-compatible `/v1/chat/completions` endpoint.
- Model switching between vision and text backends.

### 5. Structured Vision Tasks

Add task-specific tools and UI flows:

- Screenshot analysis.
- Table extraction from images.
- UI element inspection.
- Invoice and document field extraction.
- Code screenshot transcription.
- Multi-image comparison.
- JSON schema-guided extraction.

### 6. Model Management

Add a local model management page:

- Installed model inventory.
- Download progress.
- Active backend and loaded model.
- GPU memory usage.
- Load/unload controls.
- Default model selection.

### 7. Performance and Safety

Improve operational behavior:

- Idle model unload.
- GPU memory checks before loading.
- Request timing and token metrics.
- Upload size limits.
- Optional LAN authentication for the Gradio UI.
- Temporary file cleanup.

## Development

Run tests:

```bash
venv-tf/bin/python -m pytest tests -q
```

Check dependencies:

```bash
venv-tf/bin/python -m pip check
```

## License

No license has been selected yet. Add one before publishing for broader reuse.
