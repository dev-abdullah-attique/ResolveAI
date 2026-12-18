import unittest
from io import BytesIO

from pypdf import PdfReader

from services.report import make_pdf


class PdfReportTests(unittest.TestCase):
    def test_report_formats_structured_data_as_readable_sections(self):
        result = {
            "classification": {
                "document_type": "Residential lease",
                "jurisdiction_if_explicit": "Sindh, Pakistan",
                "confidence": "high",
                "reason": "The document identifies a residential tenancy.",
            },
            "analysis": {
                "summary": {
                    "plain_language_summary": "A residential lease between two parties."
                },
                "key_details": {
                    "parties": ["Tenant", "Landlord"],
                    "money_terms": ["Monthly rent: $1,200"],
                },
                "clauses": [{
                    "title": "Rent",
                    "plain_language": "Rent is due monthly.",
                    "page_or_section": "Clause 2",
                    "evidence": "Monthly rent is $1,200.",
                }],
                "obligations": [{
                    "party": "Tenant",
                    "obligation": "Pay rent",
                    "when": "Monthly",
                    "evidence": "Rent is due on the first day.",
                }],
                "deadlines": [{
                    "event": "Rent payment",
                    "date_or_trigger": "First day of each month",
                    "certainty": "explicit",
                    "evidence": "Clause 2",
                }],
                "risks": [{
                    "title": "Late fee",
                    "severity": "medium",
                    "explanation": "A daily fee may accumulate.",
                    "evidence": "Clause 3",
                    "question_for_lawyer": "Is the fee capped?",
                }],
            },
            "verification": {
                "overall_status": "supported",
                "unsupported_claims": [],
                "missing_caveats": ["Confirm exact signing date."],
                "corrections": [],
            },
            "action_plan": {
                "checklist": ["Confirm payment details."],
                "questions_for_professional": ["Can the late fee be capped?"],
                "missing_information": ["Landlord notice address."],
            },
        }

        pdf = make_pdf("sample_lease.pdf", result)
        text = "\n".join(
            page.extract_text() or ""
            for page in PdfReader(BytesIO(pdf)).pages
        )

        self.assertIn("Document intelligence report", text)
        self.assertIn("Key details", text)
        self.assertIn("Monthly rent: $1,200", text)
        self.assertIn("Questions for a professional", text)
        self.assertIn("Can the late fee be capped?", text)
        self.assertIn("Prototype only", text)
        self.assertNotIn("{'checklist':", text)
        self.assertNotIn("{'document_type':", text)


if __name__ == "__main__":
    unittest.main()
