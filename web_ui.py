"""Simple Gradio UI for local MiniCPM-V image understanding."""

from __future__ import annotations

import os
from typing import Final

import gradio as gr

from mcp_server.server import _ask


MODE_DESCRIBE: Final = "Describe image"
MODE_OCR: Final = "OCR"
MODE_ASK: Final = "Ask question"

DESCRIBE_PROMPT: Final = "请详细描述这张图片的内容，包括其中的物体、场景、颜色、文字等所有可见信息。"
OCR_PROMPT: Final = "请识别并提取这张图片中的所有文字内容，保持原始格式和排版。如果没有文字，请说明图片中不包含文字。"


def build_prompt(mode: str, question: str | None) -> str:
    if mode == MODE_DESCRIBE:
        return DESCRIBE_PROMPT
    if mode == MODE_OCR:
        return OCR_PROMPT
    if mode == MODE_ASK:
        cleaned = (question or "").strip()
        if not cleaned:
            raise ValueError("请输入问题。")
        return cleaned
    raise ValueError(f"未知模式: {mode}")


def answer_image(image_path: str | None, mode: str, question: str | None, max_tokens: int) -> str:
    if not image_path:
        return "请先上传图片。"

    try:
        prompt = build_prompt(mode, question)
        return _ask(image_path, prompt, max_tokens=max_tokens)
    except Exception as exc:  # Gradio should show operational errors as text.
        return f"处理失败: {exc}"


def create_demo() -> gr.Blocks:
    with gr.Blocks(title="MiniCPM Vision", fill_height=True) as demo:
        gr.Markdown("# MiniCPM Vision\n本地图片描述、OCR 和图片问答。")

        with gr.Row(equal_height=True):
            with gr.Column(scale=1, min_width=320):
                image = gr.Image(label="图片", type="filepath", height=360)
                mode = gr.Radio(
                    choices=[MODE_DESCRIBE, MODE_OCR, MODE_ASK],
                    value=MODE_DESCRIBE,
                    label="模式",
                )
                question = gr.Textbox(
                    label="问题",
                    placeholder="选择 Ask question 时输入你想问图片的问题",
                    lines=3,
                )
                max_tokens = gr.Slider(
                    minimum=64,
                    maximum=2048,
                    value=512,
                    step=64,
                    label="最大输出 tokens",
                )
                run = gr.Button("识别", variant="primary")

            with gr.Column(scale=1, min_width=320):
                output = gr.Textbox(label="结果", lines=18, buttons=["copy"])

        run.click(
            fn=answer_image,
            inputs=[image, mode, question, max_tokens],
            outputs=output,
        )
        question.submit(
            fn=answer_image,
            inputs=[image, mode, question, max_tokens],
            outputs=output,
        )

    return demo


def create_theme() -> gr.Theme:
    return gr.themes.Soft(
        primary_hue="blue",
        neutral_hue="slate",
        radius_size="sm",
        text_size="md",
    )


def main() -> None:
    host = os.environ.get("MINICPM_UI_HOST", "0.0.0.0")
    port = int(os.environ.get("MINICPM_UI_PORT", "7860"))
    create_demo().queue().launch(
        server_name=host,
        server_port=port,
        theme=create_theme(),
    )


if __name__ == "__main__":
    main()
