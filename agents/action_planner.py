from config.prompts import LEGAL_BOUNDARY
from llm.provider import generate_json

def build_action_plan(analysis, provider, model=None):
    prompt = LEGAL_BOUNDARY + """
Turn this verified document analysis into a practical checklist.
Do not give legal advice or invent dates. Return ONLY JSON:
{"checklist":["..."],"questions_for_professional":["..."],
 "missing_information":["..."]}
ANALYSIS:
""" + str(analysis)
    return generate_json(prompt, provider, model)
