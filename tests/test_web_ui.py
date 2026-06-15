import unittest
from unittest.mock import Mock, patch

import web_ui


class WebUiTests(unittest.TestCase):
    def test_build_prompt_for_ocr(self):
        self.assertIn("识别", web_ui.build_prompt("OCR", "ignored"))

    def test_build_prompt_for_custom_question_requires_text(self):
        with self.assertRaisesRegex(ValueError, "请输入问题"):
            web_ui.build_prompt("Ask question", "   ")

    def test_answer_image_requires_image(self):
        result = web_ui.answer_image(None, "Describe image", "", 256)

        self.assertIn("请先上传图片", result)

    def test_answer_image_calls_model_with_prompt(self):
        with patch("web_ui._ask", return_value="answer") as ask:
            result = web_ui.answer_image("/tmp/sample.png", "Ask question", "What is shown?", 128)

        self.assertEqual(result, "answer")
        ask.assert_called_once_with("/tmp/sample.png", "What is shown?", max_tokens=128)

    def test_create_demo_builds_without_gradio_api_errors(self):
        demo = web_ui.create_demo()

        self.assertIsNotNone(demo)

    def test_main_launches_with_supported_gradio_arguments(self):
        demo = Mock()
        queued = Mock()
        demo.queue.return_value = queued

        with patch("web_ui.create_demo", return_value=demo), patch("web_ui.create_theme", return_value="theme"):
            web_ui.main()

        queued.launch.assert_called_once()
        _, kwargs = queued.launch.call_args
        self.assertNotIn("show_api", kwargs)
        self.assertEqual(kwargs["server_name"], "0.0.0.0")
        self.assertEqual(kwargs["server_port"], 7860)


if __name__ == "__main__":
    unittest.main()
