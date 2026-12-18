from llm.provider import generate
from llm.json_utils import parse_json
from config.prompts import ANALYZE_PROMPT

def analyze(text, provider):
    prompt = ANALYZE_PROMPT.format(document=text[:24000])
    return parse_json(generate(prompt, provider))
