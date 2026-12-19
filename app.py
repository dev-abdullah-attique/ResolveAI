import logging

import streamlit as st

from agents.qa_agent import answer_question, clean_answer
from document.extract import extract_text
from document.chunking import make_chunks, retrieve_chunks
from workflows.graph import run_analysis
from services.storage import init_db, save_run, list_runs
from services.report import make_pdf
from services.ui import (inject_css, esc, badge, hero, notice, section_title,
                         card, kv_table, checklist, answer_block, print_button,
                         footer)
from llm.provider import (
    ProviderError,
    get_available_models,
    get_model_details,
    provider_status,
)


def show_provider_error(action):
    logging.exception("Both AI providers failed while %s", action)
    st.markdown(notice(
        "danger",
        "ResolveAI couldn't complete this request. The AI services may be "
        "temporarily busy; please try again shortly. If the problem continues, "
        "check your provider API keys and model settings.",
    ), unsafe_allow_html=True)

# ---------------------------------------------------------------- bootstrap
st.set_page_config(page_title="ResolveAI", page_icon="⚖️", layout="wide")
init_db()
inject_css()

# ---------------------------------------------------------------- hero
st.markdown(hero(
    "⚖️ ResolveAI",
    "Understand documents. Identify issues. Take informed action.",
    pills=["Prototype", "Multi-agent analysis", "Document-grounded Q&A"],
), unsafe_allow_html=True)
st.markdown(notice("warning",
    "Prototype only — not legal advice. Verify important decisions with a qualified lawyer."
), unsafe_allow_html=True)

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown('<div class="ra-side-title">AI configuration</div>', unsafe_allow_html=True)
    provider = st.selectbox(
        "AI provider",
        ["gemini", "groq"],
        format_func=lambda value: value.title(),
    )
    try:
        available_models = get_available_models(provider)
    except ValueError as error:
        st.markdown(notice("danger", f"Model configuration error: {esc(str(error))}"),
                    unsafe_allow_html=True)
        st.stop()
    model = st.selectbox(
        "Model",
        available_models,
        format_func=lambda value: (
            f"{value} · {get_model_details(value)['context_window']}"
        ),
        key=f"model_choice_{provider}",
    )
    model_details = get_model_details(model)
    st.caption(
        f"Context: {model_details['context_window']} · "
        f"Rate limits: {model_details['rate_limits']}. "
        "Exact quotas depend on your account and plan."
    )
    st.markdown(f'<div class="ra-side-card">{esc(provider_status())}</div>', unsafe_allow_html=True)
    st.markdown('<div class="ra-side-title" style="margin-top:18px">Recent analyses</div>',
                unsafe_allow_html=True)
    runs = list_runs()
    if runs:
        items = "".join(
            f'<div class="ra-history-item"><span class="doc">📄 {esc(r["document_name"])}</span>'
            f'<span class="when">{esc(r["created_at"][:10])}</span></div>'
            for r in runs
        )
        st.markdown(f'<div class="ra-side-card">{items}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="ra-side-card">No analyses yet.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- upload
uploaded = st.file_uploader("Upload a text-based PDF or DOCX", type=["pdf", "docx"])
if uploaded:
    try:
        text = extract_text(uploaded)
    except Exception as e:
        st.markdown(notice("danger", f"Could not read this document: {e}"), unsafe_allow_html=True)
        st.stop()

    if len(text.strip()) < 80:
        st.markdown(notice("danger",
            "Not enough selectable text was found. Scanned/image-only PDFs are not supported "
            "in this MVP. Use a text-based PDF or DOCX."), unsafe_allow_html=True)
        st.stop()

    st.markdown(notice("success", f"Extracted {len(text):,} characters from “{uploaded.name}”."),
                unsafe_allow_html=True)
    with st.expander("👁 Preview extracted text"):
        st.text(text[:6000])

    if st.button("🔍 Analyze document", type="primary"):
        progress = st.progress(0.0, text="Queuing agents…")
        steps = ["Classifying document…", "Analyzing clauses & risks…",
                 "Verifying against source…", "Building action plan…"]
        for i, s in enumerate(steps):
            progress.progress((i + 1) / (len(steps) + 1), text=s)
        try:
            result = run_analysis(text, uploaded.name, provider, model)
        except ProviderError:
            progress.empty()
            show_provider_error("analyzing the document")
            st.stop()
        progress.progress(1.0, text="Done — saving report.")
        st.session_state["analysis"] = result
        st.session_state["doc_text"] = text
        st.session_state["doc_name"] = uploaded.name
        save_run(uploaded.name, result)
        st.balloons()
        progress.empty()

# ---------------------------------------------------------------- report
if "analysis" in st.session_state:
    result = st.session_state["analysis"]
    meta = result.get("classification", {})
    summary = result.get("summary", {})
    verification = result.get("verification", {})
    v_status = str(verification.get("overall_status", "")).lower()

    st.markdown('<hr class="ra-page-break"/>', unsafe_allow_html=True)
    st.markdown(section_title("Results", "📋 Document intelligence report"),
                unsafe_allow_html=True)

    # Header card: classification + confidence + verification status
    conf = str(meta.get("confidence", "")).lower()
    v_kind = "ok" if v_status == "supported" else ("medium" if v_status else "unclear")
    header_html = (
        f'<div class="ra-card"><h4>{esc(meta.get("document_type", "Document"))} '
        f'{badge(conf or "n/a")} {badge(v_status or "not verified", v_kind)}</h4>'
        f'<p>{esc(meta.get("reason", ""))}</p></div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

    st.markdown(card("💬 Plain-language summary",
                     esc(summary.get("plain_language_summary", "No summary returned."))),
                unsafe_allow_html=True)

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Clauses extracted", len(result.get("clauses", [])))
    col2.metric("Obligations", len(result.get("obligations", [])))
    col3.metric("Deadlines", len(result.get("deadlines", [])))
    col4.metric("Potential issues", len(result.get("risks", [])))

    tabs = st.tabs(["🧭 Key details", "📑 Clauses", "📅 Obligations & dates",
                    "⚠️ Potential issues", "✅ Action plan", "💡 Ask document"])

    with tabs[0]:
        st.markdown(kv_table(result.get("key_details", {})), unsafe_allow_html=True)
        with st.expander("View raw JSON"):
            st.json(result.get("key_details", {}))

    with tabs[1]:
        clauses = result.get("clauses", [])
        if not clauses:
            st.markdown(notice("info", "No specific clauses were identified."),
                        unsafe_allow_html=True)
        for c in clauses:
            loc = c.get("page_or_section", "")
            title = esc(c.get("title", "Clause"))
            where = f' <span class="ra-badge default">{esc(loc)}</span>' if loc else ""
            with st.expander(f"📑 {c.get('title', 'Clause')}"):
                st.markdown(
                    f'<div class="ra-card"><h4>{title}{where}</h4>'
                    f'<p>{esc(c.get("plain_language", ""))}</p>'
                    f'<div class="ra-evidence">📎 Evidence: '
                    f'{esc(c.get("evidence", "Not supplied"))}</div></div>',
                    unsafe_allow_html=True)

    with tabs[2]:
        st.markdown(section_title("Responsibilities", "Obligations"), unsafe_allow_html=True)
        obligations = result.get("obligations", [])
        if obligations:
            st.dataframe(obligations, width="stretch", hide_index=True)
        else:
            st.markdown(notice("info", "No explicit obligations were identified."),
                        unsafe_allow_html=True)
        st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
        st.markdown(section_title("Timing", "Important dates"), unsafe_allow_html=True)
        deadlines = result.get("deadlines", [])
        if deadlines:
            st.dataframe(deadlines, width="stretch", hide_index=True)
        else:
            st.markdown(notice("info", "No explicit dates or triggers were identified."),
                        unsafe_allow_html=True)

    with tabs[3]:
        risks = result.get("risks", [])
        order = {"high": 0, "medium": 1, "low": 2, "unclear": 3}
        risks_sorted = sorted(risks, key=lambda r: order.get(str(r.get("severity", "")).lower(), 4))
        if not risks_sorted:
            st.markdown(notice("success", "No potential issues were flagged by the analysis."),
                        unsafe_allow_html=True)
        for r in risks_sorted:
            sev = str(r.get("severity", "Unrated")).lower()
            icon = {"high": "🔴", "medium": "🟠", "low": "🟢"}.get(sev, "⚪")
            with st.expander(f"{icon} {r.get('severity', 'Unrated').title()} · {r.get('title', 'Potential issue')}"):
                st.markdown(
                    f'<div class="ra-card"><h4>{badge(sev)} {esc(r.get("title", "Potential issue"))}</h4>'
                    f'<p>{esc(r.get("explanation", ""))}</p>'
                    f'<div class="ra-evidence">📎 Evidence: {esc(r.get("evidence", "Not supplied"))}</div>'
                    f'<p style="margin-top:10px"><b>❓ Question for a lawyer:</b> '
                    f'{esc(r.get("question_for_lawyer", ""))}</p></div>',
                    unsafe_allow_html=True)

    with tabs[4]:
        plan = result.get("action_plan", {})
        st.markdown(section_title("Checklist", "What you can do next"), unsafe_allow_html=True)
        for i, item in enumerate(result.get("action_checklist", []), 1):
            st.checkbox(item, key=f"action_{i}")
        questions = plan.get("questions_for_professional", [])
        missing = plan.get("missing_information", [])
        if questions:
            st.markdown(
                section_title("Bring to a professional", "Questions worth asking")
                + checklist(questions, variant="q"),
                unsafe_allow_html=True)
        if missing:
            st.markdown(
                section_title("Gaps", "Information still missing")
                + checklist(missing, variant="missing"),
                unsafe_allow_html=True)

    with tabs[5]:
        question = st.text_input("Ask a question about this document",
                                 placeholder="e.g. What is the termination notice period?")
        if st.button("💡 Ask ResolveAI", type="secondary") and question:
            chunks = make_chunks(st.session_state["doc_text"])
            context = retrieve_chunks(question, chunks, top_k=4)
            try:
                with st.spinner("Finding supporting passages…"):
                    answer = answer_question(question, context, provider, model)
            except ProviderError:
                show_provider_error("answering a document question")
            else:
                st.session_state["last_q"] = question
                st.session_state["last_a"] = answer
                st.session_state["last_context"] = context
        if st.session_state.get("last_a"):
            st.markdown(f"**Q:** {esc(st.session_state['last_q'])}", unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown(answer_block(clean_answer(st.session_state["last_a"])))
        passages = st.session_state.get("last_context", [])
        if passages:
            with st.expander("📚 Supporting passages used"):
                for p in passages:
                    st.markdown(
                        card(f"{esc(p['label'])} · relevance {p['score']:.2f}",
                             esc(p["text"][:400]) + ("…" if len(p["text"]) > 400 else "")),
                        unsafe_allow_html=True)

    # ---------------------------------------------------------------- export
    st.markdown('<hr class="ra-page-break"/>', unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    pdf = make_pdf(st.session_state["doc_name"], result)
    with c1:
        st.download_button("⬇️ Download analysis report (PDF)", pdf,
                           file_name="resolveai_report.pdf", mime="application/pdf",
                           type="primary", icon=":material/download:",
                           on_click="ignore", width="stretch")
    with c2:
        print_button()

    with st.expander("🔎 Verification notes"):
        st.markdown(
            card("Automated consistency check", "") + kv_table(verification),
            unsafe_allow_html=True)
        st.caption("Verification is an automated consistency check, not legal validation.")

    st.markdown(footer(
        f"ResolveAI · report for “{st.session_state['doc_name']}” · "
        "Prototype only — informational, not legal advice."), unsafe_allow_html=True)
else:
    st.markdown(notice("info",
        "Upload a document to begin. Use fictional or public sample documents for the "
        "hackathon demo."), unsafe_allow_html=True)
