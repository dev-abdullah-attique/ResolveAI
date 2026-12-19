# ResolveAI — Legal Document Intelligence

Streamlit + Python + LangGraph + Gemini/Groq.

## Features
- PDF/DOCX text extraction
- Document classification
- Plain-language summary and key details
- Clause, obligation, deadline and potential-issue extraction
- Verification agent
- Document-grounded Q&A using local TF-IDF retrieval
- Action checklist and PDF report

## Run locally
1. Python 3.11 or 3.12 recommended.
2. `python -m venv .venv`
3. Activate the environment.
4. `pip install -r requirements.txt`
5. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
6. Add your own Gemini and/or Groq API keys.
7. `streamlit run app.py`

## Deploy
Push this repository to GitHub. In Streamlit Community Cloud, create an app using
`app.py` as the entrypoint. Paste the secrets into Advanced settings > Secrets.
Never commit the real secrets file.
See [Deployeguide.txt](./Deployeguide.txt) for the required keys and optional
model-list settings.

## Limitations
- Scanned/image-only PDFs are not OCR'd in this MVP.
- Q&A searches only the uploaded document, not current legislation.
- SQLite on Community Cloud is ephemeral; don't use it for important persistent records.
- No authentication or multi-user privacy isolation is implemented.
- The output is informational and must be reviewed by a qualified professional.
- Use fictional/public demo documents; do not upload confidential client records.
