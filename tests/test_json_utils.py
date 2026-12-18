import unittest

from llm.json_utils import parse_json


class ParseJsonTests(unittest.TestCase):
    def test_parses_json_in_markdown_fence(self):
        self.assertEqual(parse_json('```JSON\n{"status": "ok"}\n```'), {"status": "ok"})

    def test_extracts_json_from_surrounding_text(self):
        self.assertEqual(
            parse_json('Here is the result:\n{"status": "ok"}\nDone.'),
            {"status": "ok"},
        )

    def test_empty_response_has_clear_error(self):
        with self.assertRaisesRegex(ValueError, "empty response"):
            parse_json(" \n ")

    def test_malformed_response_has_clear_error(self):
        with self.assertRaisesRegex(ValueError, "valid JSON"):
            parse_json('{"status":}')


if __name__ == "__main__":
    unittest.main()
