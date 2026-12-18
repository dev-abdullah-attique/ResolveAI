import json
import streamlit as st
from document.extract import extract_text
from document.chunking import make_chunks, retrieve_chunks
from workflows.graph import run_analysis
from services.storage import init_db, save_run, list_runs
from services.report import make_pdf
from llm.provider import provider_status

st.set_page_config(page_title="ResolveAI", page_icon="⚖️", layout="wide")
init_db()

st.title("⚖️ ResolveAI")
st.caption("Understand documents. Identify issues. Take informed action.")
st.warning("Prototype only — not legal advice. Verify important decisions with a qualified lawyer.")

with st.sidebar:
    st.header("AI configuration")
    provider = st.selectbox("Primary provider", ["gemini", "groq"])
    st.caption(provider_status())
    st.divider()
    st.subheader("Recent analyses")
    for item in list_runs():
        st.caption(f"{item['created_at']} · {item['document_name']}")

uploaded = st.file_uploader("Upload a text-based PDF or DOCX", type=["pdf", "docx"])
if uploaded:
    try:
        text = extract_text(uploaded)
    except Exception as e:
        st.error(f"Could not read this document: {e}")
        st.stop()

    if len(text.strip()) < 80:
        st.error("Not enough selectable text was found. Scanned/image-only PDFs are not supported in this MVP. Use a text-based PDF or DOCX.")
        st.stop()

    st.success(f"Extracted {len(text):,} characters.")
    with st.expander("Preview extracted text"):
        st.text(text[:6000])

    if st.button("Analyze document", type="primary"):
        with st.spinner("ResolveAI agents are analyzing the document..."):
            result = run_analysis(text, uploaded.name, provider)
            st.session_state["analysis"] = result
            st.session_state["doc_text"] = text
            st.session_state["doc_name"] = uploaded.name
            save_run(uploaded.name, result)

if "analysis" in st.session_state:
    result = st.session_state["analysis"]
    st.divider()
    st.header("Document intelligence report")

    meta = result.get("classification", {})
    st.subheader(meta.get("document_type", "Document"))
    st.write(meta.get("reason", ""))

    summary = result.get("summary", {})
    st.subheader("Plain-language summary")
    st.write(summary.get("plain_language_summary", "No summary returned."))

    col1, col2, col3 = st.columns(3)
    col1.metric("Clauses extracted", len(result.get("clauses", [])))
    col2.metric("Obligations", len(result.get("obligations", [])))
    col3.metric("Potential issues", len(result.get("risks", [])))

    tabs = st.tabs(["Key details", "Clauses", "Obligations & dates", "Potential issues", "Action plan", "Ask document"])
    with tabs[0]:
        st.json(result.get("key_details", {}))
    with tabs[1]:
        for c in result.get("clauses", []):
            with st.expander(c.get("title", "Clause")):
                st.write(c.get("plain_language", ""))
                st.caption("Evidence: " + c.get("evidence", "Not supplied"))
    with tabs[2]:
        st.write("Obligations")
        st.dataframe(result.get("obligations", []), use_container_width=True)
        st.write("Important dates")
        st.dataframe(result.get("deadlines", []), use_container_width=True)
    with tabs[3]:
        for r in result.get("risks", []):
            with st.expander(f"{r.get('severity','Unrated')} · {r.get('title','Potential issue')}"):
                st.write(r.get("explanation", ""))
                st.write("Evidence:", r.get("evidence", "Not supplied"))
                st.write("Suggested question:", r.get("question_for_lawyer", ""))
    with tabs[4]:
        for i, item in enumerate(result.get("action_checklist", []), 1):
            st.checkbox(item, key=f"action_{i}")
    with tabs[5]:
        question = st.text_input("Ask a question about this document")
        if st.button("Ask ResolveAI") and question:
            chunks = make_chunks(st.session_state["doc_text"])
            context = retrieve_chunks(question, chunks, top_k=4)
            from agents.qa_agent import answer_question
            with st.spinner("Finding supporting passages..."):
                answer = answer_question(question, context, provider)
            st.markdown(answer)

    pdf = make_pdf(st.session_state["doc_name"], result)
    st.download_button("Download analysis report (PDF)", pdf, file_name="resolveai_report.pdf", mime="application/pdf")
    with st.expander("Verification notes"):
        st.write(result.get("verification", {}))
        st.caption("Verification is an automated consistency check, not legal validation.")
else:
    st.info("Upload a document to begin. Use fictional or public sample documents for the hackathon demo.")
