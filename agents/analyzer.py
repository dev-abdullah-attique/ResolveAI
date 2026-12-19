from llm.provider import generate_json
from config.prompts import ANALYZE_PROMPT

def analyze(text, provider, model=None):
    prompt = ANALYZE_PROMPT.format(document=text[:24000])
    return generate_json(prompt, provider, model)
