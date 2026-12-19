from llm.provider import generate_json
from config.prompts import CLASSIFY_PROMPT

def classify(text, provider, model=None):
    prompt = CLASSIFY_PROMPT.format(document=text[:18000])
    return generate_json(prompt, provider, model)
