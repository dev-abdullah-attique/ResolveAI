import unittest
from unittest.mock import patch

from agents.qa_agent import answer_question, clean_answer
from document.chunking import retrieve_chunks


class DailyRentRetrievalTests(unittest.TestCase):
    def test_daily_rent_question_prioritizes_monthly_rent_evidence(self):
        monthly_rent = "Monthly rent is $1,200, payable on the first day of each month."
        other_rent = "Any change to rent must be made in writing and signed by both parties."

        passages = retrieve_chunks(
            "What is the daily rent amount?", [other_rent, monthly_rent], top_k=2
        )

        self.assertEqual(passages[0]["text"], monthly_rent)


class QuestionAnsweringPromptTests(unittest.TestCase):
    @patch("agents.qa_agent.generate", return_value="About $40 per day.")
    def test_prompt_allows_cited_monthly_to_daily_calculation(self, generate):
        answer_question(
            "What is the daily rent?",
            [{
                "label": "Passage 1",
                "text": "The monthly rent is $1,200.",
                "score": 0.8,
            }],
            "gemini",
        )

        prompt = generate.call_args.args[0]
        self.assertIn("monthly rent / 30", prompt)
        self.assertIn("30-day month", prompt)
        self.assertIn("[Passage 1]", prompt)
        self.assertIn("Do not output formulas, equations, LaTeX", prompt)
        self.assertIn("distinguish rent from a security deposit", prompt)

    @patch(
        "agents.qa_agent.generate",
        return_value=r"""Monthly rent is PKR 85,000 [Passage 2].

[ \text{Daily rent} = \frac{85{,}000}{30} \approx 2{,}833.33 \text{ PKR} ]

[ \text{12-day rent} = 2{,}833.33 \times 12 \approx 33{,}999.96 \text{ PKR} ]

The 12-day rent is approximately PKR 34,000.""",
    )
    def test_removes_latex_equation_lines_but_keeps_answer_and_citation(self, generate):
        answer = answer_question(
            "What is the 12-day rent?",
            [{"label": "Passage 2", "text": "Monthly rent is PKR 85,000.", "score": 0.8}],
            "gemini",
        )

        self.assertIn("The 12-day rent is approximately PKR 34,000.", answer)
        self.assertIn("[Passage 2]", answer)
        self.assertNotIn(r"\text", answer)
        self.assertNotIn(r"\frac", answer)

    def test_clean_answer_can_sanitize_a_saved_response(self):
        answer = clean_answer(
            "The rent is PKR 34,000 [Passage 2].\n"
            r"[\text{12-day rent} = \frac{85,000}{30} \times 12]"
        )

        self.assertIn("The rent is PKR 34,000 [Passage 2].", answer)
        self.assertNotIn(r"\text", answer)


if __name__ == "__main__":
    unittest.main()
