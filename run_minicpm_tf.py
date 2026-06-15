"""MiniCPM-V 4.6 - Transformers 版本"""
import sys
from pathlib import Path

MODEL_DIR = Path(__file__).parent / "models" / "MiniCPM-V-4.6"

def load_model():
    from transformers import AutoModelForImageTextToText, AutoProcessor
    import torch

    print("加载模型中...", file=sys.stderr)
    processor = AutoProcessor.from_pretrained(str(MODEL_DIR), trust_remote_code=True)
    model = AutoModelForImageTextToText.from_pretrained(
        str(MODEL_DIR), dtype=torch.bfloat16, device_map="auto", trust_remote_code=True
    )
    print("✅ 模型已加载", file=sys.stderr)
    return model, processor

def ask_image(model, processor, image_path: str, question: str) -> str:
    from PIL import Image
    img = Image.open(image_path).convert("RGB")
    messages = [{"role": "user", "content": [
        {"type": "image", "image": img},
        {"type": "text", "text": question},
    ]}]
    inputs = processor.apply_chat_template(
        messages, tokenize=True, add_generation_prompt=True,
        return_dict=True, return_tensors="pt",
    ).to(model.device)
    generated_ids = model.generate(**inputs, max_new_tokens=512)
    trimmed = [out[len(inp):] for inp, out in zip(inputs.input_ids, generated_ids)]
    return processor.batch_decode(trimmed, skip_special_tokens=True)[0]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python run_minicpm_tf.py <图片路径> [问题]")
        sys.exit(0)
    img = sys.argv[1]
    q = sys.argv[2] if len(sys.argv) >= 3 else "请详细描述这张图片的内容"
    model, processor = load_model()
    print(f"\n📷 {img}\n❓ {q}\n{'─'*50}")
    print(ask_image(model, processor, img, q))
