"""
MiniCPM-V 4.6 MCP Server (Transformers 版本)
提供图片理解能力供各 Agent 调用
"""
import sys
from pathlib import Path
from mcp.server.fastmcp import FastMCP

MODEL_DIR = Path(__file__).resolve().parent.parent / "models" / "MiniCPM-V-4.6"

mcp = FastMCP(
    "minicpm-vision",
    instructions=(
        "MiniCPM-V 4.6 视觉理解服务。"
        "提供三个工具: describe_image(描述图片), ocr_image(识别文字), ask_about_image(图片问答)。"
        "所有工具接受图片文件绝对路径, 返回文本结果。"
    ),
)

_model = None
_processor = None

def validate_model_dir() -> None:
    required_files = [
        MODEL_DIR / "config.json",
        MODEL_DIR / "tokenizer.json",
        MODEL_DIR / "model.safetensors",
    ]
    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "MiniCPM model directory is incomplete. Missing: " + ", ".join(missing)
        )

def resolve_image_path(image_path: str) -> Path:
    path = Path(image_path).expanduser()
    if not path.is_absolute():
        raise ValueError("image_path must be an absolute path")
    if not path.exists():
        raise FileNotFoundError(f"Image file does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"Image path is not a file: {path}")
    return path

def load_rgb_image(image_path: str):
    from PIL import Image, UnidentifiedImageError

    path = resolve_image_path(image_path)
    try:
        with Image.open(path) as image:
            return image.convert("RGB")
    except UnidentifiedImageError as exc:
        raise ValueError(f"Could not open image: {path}") from exc
    except OSError as exc:
        raise ValueError(f"Could not open image: {path}: {exc}") from exc

def get_model():
    global _model, _processor
    if _model is None:
        from transformers import AutoModelForImageTextToText, AutoProcessor
        import torch
        validate_model_dir()
        print("[minicpm-vision] 加载模型中...", file=sys.stderr)
        _processor = AutoProcessor.from_pretrained(str(MODEL_DIR), trust_remote_code=True)
        _model = AutoModelForImageTextToText.from_pretrained(
            str(MODEL_DIR), dtype=torch.bfloat16, device_map="auto", trust_remote_code=True
        )
        print("[minicpm-vision] ✅ 模型已加载", file=sys.stderr)
    return _model, _processor


def _ask(image_path: str, question: str, max_tokens: int = 512) -> str:
    img = load_rgb_image(image_path)
    model, processor = get_model()
    messages = [{"role": "user", "content": [
        {"type": "image", "image": img},
        {"type": "text", "text": question},
    ]}]
    inputs = processor.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=True,
        return_dict=True, return_tensors="pt",
    ).to(model.device)
    generated_ids = model.generate(**inputs, max_new_tokens=max_tokens)
    trimmed = [out[len(inp):] for inp, out in zip(inputs.input_ids, generated_ids)]
    return processor.batch_decode(trimmed, skip_special_tokens=True)[0]


@mcp.tool(structured_output=False)
def describe_image(image_path: str) -> str:
    """
    描述一张图片的内容。
    Args:
        image_path: 图片文件的绝对路径
    Returns:
        对图片内容的详细描述
    """
    return _ask(image_path, "请详细描述这张图片的内容，包括其中的物体、场景、颜色、文字等所有可见信息。")


@mcp.tool(structured_output=False)
def ocr_image(image_path: str) -> str:
    """
    识别图片中的文字内容（OCR）。
    Args:
        image_path: 图片文件的绝对路径
    Returns:
        图片中识别出的所有文字
    """
    return _ask(image_path, "请识别并提取这张图片中的所有文字内容，保持原始格式和排版。如果没有文字，请说明图片中不包含文字。")


@mcp.tool(structured_output=False)
def ask_about_image(image_path: str, question: str) -> str:
    """
    对图片提出任意问题并获取回答。
    Args:
        image_path: 图片文件的绝对路径
        question: 关于图片的问题
    Returns:
        对问题的回答
    """
    return _ask(image_path, question)


if __name__ == "__main__":
    mcp.run(transport="stdio")
