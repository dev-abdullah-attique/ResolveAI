import os
import re
import time

import streamlit as st

from llm.json_utils import parse_json

RETRY_DELAY_SECONDS = 1
GEMINI_DEFAULT_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.6-flash",
    "gemini-4-hydrogen",
)
GROQ_DEFAULT_MODELS = (
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
)
MODEL_DETAILS = {
    "gemini-4-hydrogen": {
        "context_window": "1M tokens",
        "rate_limits": "Free-tier quota varies by project and model",
    },
    "gemini-3.8-flash": {
        "context_window": "1M tokens",
        "rate_limits": "Free-tier quota varies by project and model",
    },
    "gemini-3.5-flash-lite": {
        "context_window": "1M tokens",
        "rate_limits": "Free-tier quota varies by project and model",
    },
    "gemini-3.6-flash": {
        "context_window": "1M tokens",
        "rate_limits": "Free-tier quota varies by project and model",
    },
    "gemini-3.1-flash-lite": {
        "context_window": "1M tokens",
        "rate_limits": "Free-tier quota varies by project and model",
    },
    "openai/gpt-oss-120b": {
        "context_window": "131,072 tokens",
        "rate_limits": "10 RPM, 100 RPD, 8K TPM, 200K TPD (Free plan reference)",
    },
    "openai/gpt-oss-20b": {
        "context_window": "131,072 tokens",
        "rate_limits": "10 RPM, 100 RPD, 8K TPM, 200K TPD (Free plan reference)",
    },
    "qwen/qwen3.8-27b": {
        "context_window": "131,072 tokens",
        "rate_limits": "10 RPM, 100 RPD, 8K TPM, 200K TPD (Free plan reference)",
    },
}


class ProviderError(RuntimeError):
    """Raised when neither configured AI provider can complete a request."""


def _secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)


def provider_status():
    g = bool(_secret("GEMINI_API_KEY"))
    q = bool(_secret("GROQ_API_KEY"))
    return f"Gemini configured: {'yes' if g else 'no'} · Groq configured: {'yes' if q else 'no'}"


def get_available_models(provider):
    if provider == "gemini":
        return _configured_models("gemini", GEMINI_DEFAULT_MODELS)
    if provider == "groq":
        return _configured_models("groq", GROQ_DEFAULT_MODELS)
    raise ValueError(f"Unsupported AI provider: {provider}")


def get_model_details(model):
    return MODEL_DETAILS.get(model, {
        "context_window": "Check provider model documentation",
        "rate_limits": "Account-specific; check provider console",
    })


def _call_gemini(prompt, model=None):
    from google import genai
    key = _secret("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    client = genai.Client(api_key=key)
    model = model or _secret("GEMINI_MODEL") or GEMINI_DEFAULT_MODELS[0]
    response = client.models.generate_content(model=model, contents=prompt)
    return response.text or ""


def _call_groq(prompt, model=None):
    from groq import Groq
    key = _secret("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not configured")
    client = Groq(api_key=key)
    model = model or _secret("GROQ_MODEL") or GROQ_DEFAULT_MODELS[0]
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    return response.choices[0].message.content or ""


def _require_text(response):
    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI provider returned an empty response")
    return response


def _is_transient_error(error):
    for attribute in ("status_code", "status", "code"):
        value = getattr(error, attribute, None)
        if str(value) in {"408", "429", "500", "502", "503", "504"}:
            return True

    message = str(error).lower()
    if re.search(r"\b(?:408|429|500|502|503|504)\b", message):
        return True
    return any(marker in message for marker in (
        "unavailable",
        "resource_exhausted",
        "too many requests",
        "rate limit",
        "rate_limit",
    ))


def _request_text(provider, prompt):
    for attempt in range(2):
        try:
            return _require_text(provider(prompt))
        except Exception as error:
            empty_response = (
                isinstance(error, ValueError)
                and str(error) == "AI provider returned an empty response"
            )
            if attempt == 1 or not (empty_response or _is_transient_error(error)):
                raise
            time.sleep(RETRY_DELAY_SECONDS)


def _configured_models(provider_name, defaults):
    configured = _secret(f"{provider_name.upper()}_MODELS")
    if configured and str(configured).strip():
        candidates = [model.strip() for model in str(configured).split(",")]
        candidates = [model for model in candidates if model]
    else:
        preferred = _secret(f"{provider_name.upper()}_MODEL")
        candidates = ([str(preferred).strip()] if preferred and str(preferred).strip() else [])
        candidates.extend(defaults)

    candidates = list(dict.fromkeys(candidates))
    if not candidates:
        raise ValueError(f"{provider_name.upper()}_MODELS must contain a model ID")
    return candidates


def _generate_from_provider(provider_name, prompt, process_response, models=None):
    defaults = (
        GEMINI_DEFAULT_MODELS if provider_name == "gemini" else GROQ_DEFAULT_MODELS
    )
    provider_call = _call_gemini if provider_name == "gemini" else _call_groq
    failures = []

    for model in models or _configured_models(provider_name, defaults):
        try:
            response = _request_text(
                lambda request: provider_call(request, model), prompt
            )
            return process_response(response)
        except Exception as error:
            failures.append(f"{model}: {error}")
            if "is not configured" in str(error).lower():
                break

    raise RuntimeError(
        f"No {provider_name} model returned a usable response: "
        + "; ".join(failures)
    )


def _with_fallback(prompt, provider, process_response, model=None):
    primary = "gemini" if provider == "gemini" else "groq"
    backup = "groq" if primary == "gemini" else "gemini"
    if model:
        try:
            return _generate_from_provider(
                primary, prompt, process_response, models=[model]
            )
        except Exception as error:
            raise ProviderError(
                f"Selected model '{model}' from {primary} failed: {error}"
            ) from error

    try:
        return _generate_from_provider(primary, prompt, process_response)
    except Exception as first_error:
        try:
            return _generate_from_provider(backup, prompt, process_response)
        except Exception as second_error:
            raise ProviderError(
                f"Both AI providers failed. Primary: {first_error}; backup: {second_error}"
            ) from second_error

def generate(prompt, provider="gemini", model=None):
    return _with_fallback(prompt, provider, lambda response: response, model)


def generate_json(prompt, provider="gemini", model=None):
    return _with_fallback(prompt, provider, parse_json, model)
