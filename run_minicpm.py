"""MiniCPM-V 4.6 本地图片理解脚本"""
import sys
import base64
import llama_cpp
from llama_cpp.llama_chat_format import MiniCPMv26ChatHandler
from pathlib import Path

MODEL_DIR = Path(__file__).parent / "models"
MODEL_PATH = MODEL_DIR / "minicpm-v-4_6-bf16.gguf"
MMPROJ_PATH = MODEL_DIR / "mmproj-MiniCPM-V-4.6-Q8_0.gguf"

def load_model():
    print("加载模型中 (首次较慢, 约10-20秒)...", file=sys.stderr)
    chat_handler = MiniCPMv26ChatHandler(clip_model_path=str(MMPROJ_PATH), verbose=False)
    llm = llama_cpp.Llama(
        model_path=str(MODEL_PATH),
        chat_handler=chat_handler,
        n_ctx=4096,
        n_gpu_layers=99,
        verbose=False,
    )
    print("✅ 模型已加载", file=sys.stderr)
    return llm

def ask_image(llm, image_path: str, question: str, max_tokens: int = 1024) -> str:
    img_bytes = Path(image_path).read_bytes()
    img_b64 = base64.b64encode(img_bytes).decode()
    ext = Path(image_path).suffix.lstrip('.').lower()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}.get(ext, "jpeg")
    messages = [{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{img_b64}"}},
        {"type": "text", "text": question},
    ]}]
    resp = llm.create_chat_completion(messages=messages, max_tokens=max_tokens)
    return resp["choices"][0]["message"]["content"]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python run_minicpm.py <图片路径> [问题]")
        sys.exit(0)
    img = sys.argv[1]
    q = sys.argv[2] if len(sys.argv) >= 3 else "请详细描述这张图片的内容"
    llm = load_model()
    print(f"\n📷 {img}\n❓ {q}\n{'─'*50}")
    print(ask_image(llm, img, q))
