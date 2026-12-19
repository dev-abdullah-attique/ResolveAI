import unittest
from unittest.mock import call, patch

from llm.provider import ProviderError, _configured_models, generate_json


class GenerateJsonTests(unittest.TestCase):
    def setUp(self):
        models_patch = patch(
            "llm.provider._configured_models", return_value=["test-model"]
        )
        self.configured_models = models_patch.start()
        self.addCleanup(models_patch.stop)

    @patch("llm.provider._secret")
    def test_explicit_model_allowlist_preserves_order_and_removes_duplicates(
        self, secret
    ):
        secret.side_effect = lambda name: {
            "GEMINI_MODELS": "model-b, model-a,model-b"
        }.get(name, "")

        self.assertEqual(
            _configured_models("gemini", ("default-model",)),
            ["model-b", "model-a"],
        )

    @patch("llm.provider.time.sleep")
    @patch("llm.provider._call_groq", return_value='{"status": "ok"}')
    @patch("llm.provider._call_gemini", return_value="")
    def test_empty_primary_response_uses_backup(self, gemini, groq, sleep):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        self.assertEqual(gemini.call_count, 2)
        groq.assert_called_once_with("prompt", "test-model")
        sleep.assert_called_once_with(1)

    @patch("llm.provider._call_groq", return_value='{"status": "ok"}')
    @patch("llm.provider._call_gemini", return_value="not JSON")
    def test_invalid_primary_json_uses_backup(self, gemini, groq):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        gemini.assert_called_once_with("prompt", "test-model")
        groq.assert_called_once_with("prompt", "test-model")

    @patch("llm.provider._call_groq", return_value='{"status": "backup"}')
    @patch(
        "llm.provider._call_gemini",
        side_effect=[RuntimeError("model not found"), '{"status": "ok"}'],
    )
    def test_model_error_uses_next_candidate_before_backup(self, gemini, groq):
        self.configured_models.return_value = ["first-model", "second-model"]

        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})

        gemini.assert_has_calls([
            call("prompt", "first-model"),
            call("prompt", "second-model"),
        ])
        groq.assert_not_called()

    @patch("llm.provider.time.sleep")
    @patch("llm.provider._call_groq")
    @patch("llm.provider._call_gemini", side_effect=RuntimeError("503 UNAVAILABLE"))
    def test_selected_model_retries_once_without_fallback(
        self, gemini, groq, sleep
    ):
        with self.assertRaises(ProviderError):
            generate_json("prompt", "gemini", "selected-model")

        gemini.assert_has_calls([
            call("prompt", "selected-model"),
            call("prompt", "selected-model"),
        ])
        groq.assert_not_called()
        sleep.assert_called_once_with(1)

    @patch("llm.provider._call_groq", return_value='{"status": "backup"}')
    @patch(
        "llm.provider._call_gemini",
        side_effect=["not JSON", '{"status": "ok"}'],
    )
    def test_invalid_json_uses_next_candidate_before_backup(self, gemini, groq):
        self.configured_models.return_value = ["first-model", "second-model"]

        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})

        gemini.assert_has_calls([
            call("prompt", "first-model"),
            call("prompt", "second-model"),
        ])
        groq.assert_not_called()

    @patch("llm.provider.time.sleep")
    @patch(
        "llm.provider._call_groq",
        side_effect=[RuntimeError("503 UNAVAILABLE"), '{"status": "ok"}'],
    )
    @patch("llm.provider._call_gemini", return_value="")
    def test_empty_primary_and_transient_backup_failure_are_retried(
        self, gemini, groq, sleep
    ):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        self.assertEqual(gemini.call_count, 2)
        self.assertEqual(groq.call_count, 2)
        self.assertEqual(sleep.call_count, 2)

    @patch("llm.provider.time.sleep")
    @patch("llm.provider._call_groq", return_value='{"status": "ok"}')
    @patch("llm.provider._call_gemini", side_effect=RuntimeError("invalid API key"))
    def test_permanent_primary_failure_is_not_retried(self, gemini, groq, sleep):
        self.assertEqual(generate_json("prompt", "gemini"), {"status": "ok"})
        gemini.assert_called_once_with("prompt", "test-model")
        groq.assert_called_once_with("prompt", "test-model")
        sleep.assert_not_called()

    @patch("llm.provider.time.sleep")
    @patch("llm.provider._call_groq", return_value="")
    @patch("llm.provider._call_gemini", return_value="")
    def test_combined_error_when_both_providers_return_empty(self, gemini, groq, sleep):
        with self.assertRaisesRegex(RuntimeError, "Both AI providers failed") as raised:
            generate_json("prompt", "gemini")
        message = str(raised.exception)
        self.assertIn("Primary: No gemini model returned a usable response", message)
        self.assertIn("backup: No groq model returned a usable response", message)
        self.assertEqual(message.count("AI provider returned an empty response"), 2)
        self.assertEqual(gemini.call_count, 2)
        self.assertEqual(groq.call_count, 2)
        self.assertEqual(sleep.call_count, 2)


if __name__ == "__main__":
    unittest.main()
