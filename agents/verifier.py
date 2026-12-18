from llm.provider import generate
from llm.json_utils import parse_json
from config.prompts import VERIFY_PROMPT, REVISE_PROMPT

def verify(text, analysis, provider):
    verification = parse_json(generate(
        VERIFY_PROMPT.format(document=text[:24000], analysis=analysis), provider
    ))
    if verification.get("overall_status") == "needs_revision":
        revised = parse_json(generate(
            REVISE_PROMPT.format(analysis=analysis, verification=verification), provider
        ))
        return revised, verification
    return analysis, verification
