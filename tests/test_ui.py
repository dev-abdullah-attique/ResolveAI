import unittest
from unittest.mock import patch

from services.ui import answer_block, print_button


class AnswerBlockTests(unittest.TestCase):
    def test_preserves_markdown_and_formats_citations_as_native_badges(self):
        answer = "**Agreement date:** 20 December 2026 [Passage 2]"
        rendered = answer_block(answer)

        self.assertIn("**Agreement date:**", rendered)
        self.assertIn(":blue-badge[Passage 2]", rendered)
        self.assertNotIn("<", rendered)


class PrintButtonTests(unittest.TestCase):
    @patch("streamlit.html")
    @patch("streamlit.button", return_value=True)
    def test_click_runs_browser_print_script(self, button, html):
        print_button()

        button.assert_called_once_with(
            "Print this report", icon=":material/print:", key="print_report"
        )
        html.assert_called_once_with(
            "<script>window.print()</script>", unsafe_allow_javascript=True
        )

    @patch("streamlit.html")
    @patch("streamlit.button", return_value=False)
    def test_does_not_run_print_script_without_click(self, button, html):
        print_button()

        html.assert_not_called()


if __name__ == "__main__":
    unittest.main()
