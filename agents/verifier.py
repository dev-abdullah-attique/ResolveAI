from llm.provider import generate_json
from config.prompts import VERIFY_PROMPT, REVISE_PROMPT

def verify(text, analysis, provider):
    verification = generate_json(
        VERIFY_PROMPT.format(document=text[:24000], analysis=analysis), provider
    )
    if verification.get("overall_status") == "needs_revision":
        revised = generate_json(
            REVISE_PROMPT.format(analysis=analysis, verification=verification), provider
        )
        return revised, verification
    return analysis, verification
