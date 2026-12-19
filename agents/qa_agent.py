import re

from config.prompts import QA_PROMPT
from llm.provider import generate

_LATEX_COMMAND = re.compile(
    r"\\(?:text|frac|times|cdot|approx|mathrm|begin|end|left|right|"
    r"displaystyle|sum|sqrt|operatorname)\b"
)


def clean_answer(answer):
    lines = [
        line for line in str(answer).splitlines()
        if not _LATEX_COMMAND.search(line)
    ]
    return re.sub(r"\n[ \t]*\n(?:[ \t]*\n)+", "\n\n", "\n".join(lines)).strip()


def answer_question(question, passages, provider, model=None):
    context = "\n\n".join(
        f"[{p['label']}] {p['text']}" for p in passages
    ) or "No relevant passages were retrieved."
    answer = generate(
        QA_PROMPT.format(question=question, context=context), provider, model
    )
    return clean_answer(answer)
