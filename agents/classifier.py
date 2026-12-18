from llm.provider import generate
from llm.json_utils import parse_json
from config.prompts import CLASSIFY_PROMPT

def classify(text, provider):
    prompt = CLASSIFY_PROMPT.format(document=text[:18000])
    return parse_json(generate(prompt, provider))
