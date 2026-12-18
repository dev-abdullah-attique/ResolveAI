from config.prompts import QA_PROMPT
from llm.provider import generate

def answer_question(question, passages, provider):
    context = "\n\n".join(
        f"[{p['label']}] {p['text']}" for p in passages
    ) or "No relevant passages were retrieved."
    return generate(QA_PROMPT.format(question=question, context=context), provider)
