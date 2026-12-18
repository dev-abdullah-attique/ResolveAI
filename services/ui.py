"""Presentation-only helpers for the ResolveAI Streamlit UI.

These functions render HTML/CSS (from assets/*.css) and never change the
analysis pipeline, data schemas, or any core logic.
"""
import html
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

_CSS_CACHE = {}


def _read_css(name):
    if name not in _CSS_CACHE:
        path = ASSETS / name
        _CSS_CACHE[name] = path.read_text(encoding="utf-8") if path.exists() else ""
    return _CSS_CACHE[name]


def inject_css():
    """Inject theme + print stylesheets into the page (call once)."""
    import streamlit as st
    st.markdown(f"<style>{_read_css('theme.css')}</style>", unsafe_allow_html=True)
    st.markdown(f"<style>{_read_css('print.css')}</style>", unsafe_allow_html=True)


def esc(value):
    return html.escape(str(value)) if value is not None else ""


def badge(label, kind=None):
    """Colored pill badge. `kind` is a css class suffix (high/medium/low/...)."""
    cls = (kind or str(label)).strip().lower()
    if cls not in {"high", "medium", "low", "unclear", "ok"}:
        cls = "default"
    return f'<span class="ra-badge {cls}">{esc(label)}</span>'


def hero(title, tagline, pills=()):
    pills_html = "".join(f'<span class="ra-pill">{esc(p)}</span>' for p in pills)
    return f"""
    <div class="ra-hero">
      <h1>{esc(title)}</h1>
      <div class="ra-tagline">{esc(tagline)}</div>
      <div class="ra-badges">{pills_html}</div>
    </div>"""


def notice(kind, text):
    icons = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "danger": "⛔"}
    return (f'<div class="ra-notice {kind}"><span>{icons.get(kind, "")}</span>'
            f'<span>{esc(text)}</span></div>')


def section_title(kicker, title):
    return (f'<div class="ra-kicker">{esc(kicker)}</div>'
            f'<div class="ra-section-title">{esc(title)}</div>')


def card(title, body, extra=""):
    return (f'<div class="ra-card"><h4>{title}</h4><p>{body}</p>{extra}</div>')


def kv_table(data):
    """Render a dict of key details as a styled table (no raw JSON dump)."""
    if not isinstance(data, dict) or not data:
        return '<div class="ra-notice info"><span>ℹ️</span><span>No key details were identified in this document.</span></div>'
    rows = []
    for key, value in data.items():
        label = str(key).replace("_", " ")
        if isinstance(value, (list, tuple)):
            value = "<br/>".join("• " + esc(v) for v in value) if value else "—"
        elif isinstance(value, dict):
            value = "<br/>".join(f"<b>{esc(k)}:</b> {esc(v)}" for k, v in value.items()) or "—"
        else:
            value = esc(value) if value not in ("", None) else "—"
        rows.append(f"<tr><th>{esc(label)}</th><td>{value}</td></tr>")
    return '<table class="ra-kv">' + "".join(rows) + "</table>"


def checklist(items, variant="", empty_msg="Nothing listed."):
    if not items:
        return f'<div class="ra-notice info"><span>ℹ️</span><span>{esc(empty_msg)}</span></div>'
    lis = "".join(f"<li>{esc(i)}</li>" for i in items)
    cls = f"ra-checklist {variant}".strip()
    return f'<ul class="{cls}">{lis}</ul>'


_CITE_RE = re.compile(r"\[(Passage\s+\d+)\]")


def answer_block(answer):
    """Render a Q&A answer with highlighted [Passage N] citations."""
    safe = esc(answer)
    safe = _CITE_RE.sub(r'<span class="ra-cite">[\1]</span>', safe)
    safe = safe.replace("\n\n", "<br/><br/>").replace("\n", "<br/>")
    return f'<div class="ra-answer">{safe}</div>'


def print_button():
    """A button that opens the browser print dialog (purely cosmetic)."""
    import streamlit as st
    st.markdown(
        """
        <button class="ra-print-hidden" onclick="window.print()"
                style="border:none;cursor:pointer;font-weight:600;padding:.5rem 1rem;
                       border-radius:.6rem;background:#eef4ff;color:#1553ba;">
            🖨️ Print this report</button>
        """,
        unsafe_allow_html=True,
    )


def footer(text):
    return f'<div class="ra-footer">{esc(text)}</div>'
