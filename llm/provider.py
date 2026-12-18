import os
import streamlit as st

def _secret(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)

def provider_status():
    g = bool(_secret("GEMINI_API_KEY"))
    q = bool(_secret("GROQ_API_KEY"))
    return f"Gemini configured: {'yes' if g else 'no'} · Groq configured: {'yes' if q else 'no'}"

def _call_gemini(prompt):
    from google import genai
    key = _secret("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    client = genai.Client(api_key=key)
    model = _secret("GEMINI_MODEL", "gemini-3.8-flash")
    response = client.models.generate_content(model=model, contents=prompt)
    return response.text or ""

def _call_groq(prompt):
    from groq import Groq
    key = _secret("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not configured")
    client = Groq(api_key=key)
    model = _secret("GROQ_MODEL", "openai/gpt-oss-20b")
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    return response.choices[0].message.content or ""

def generate(prompt, provider="gemini"):
    primary = _call_gemini if provider == "gemini" else _call_groq
    backup = _call_groq if provider == "gemini" else _call_gemini
    try:
        return primary(prompt)
    except Exception as first_error:
        try:
            return backup(prompt)
        except Exception as second_error:
            raise RuntimeError(
                f"Both AI providers failed. Primary: {first_error}; backup: {second_error}"
            ) from second_error
