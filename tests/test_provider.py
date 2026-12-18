import unittest
from unittest.mock import patch

from llm.provider import generate_json


class GenerateJsonTests(unittest.TestCase):
    @patch("llm.provider._call_groq", return_value='{"status": "ok"}')
    @patch("llm.provider._call_gemini", return_value="")
    def test_empty_primary_response_uses_backup(self, gemini, groq):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        gemini.assert_called_once_with("prompt")
        groq.assert_called_once_with("prompt")

    @patch("llm.provider._call_groq", return_value='{"status": "ok"}')
    @patch("llm.provider._call_gemini", return_value="not JSON")
    def test_invalid_primary_json_uses_backup(self, gemini, groq):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        gemini.assert_called_once_with("prompt")
        groq.assert_called_once_with("prompt")

    @patch("llm.provider._call_groq", return_value="")
    @patch("llm.provider._call_gemini", return_value="")
    def test_combined_error_when_both_providers_return_empty(self, gemini, groq):
        with self.assertRaisesRegex(RuntimeError, "Both AI providers failed"):
            generate_json("prompt", "gemini")
        gemini.assert_called_once_with("prompt")
        groq.assert_called_once_with("prompt")


if __name__ == "__main__":
    unittest.main()
