# Provider availability and error handling

- [x] Retry a provider once for transient service-unavailable/rate-limit
      failures and empty responses, with a short bounded delay.
- [x] Preserve the primary-to-backup fallback; report both provider failures
      clearly when neither can produce a usable answer.
- [x] Show an actionable error in the Streamlit UI instead of an unhandled
      traceback when analysis or document Q&A cannot complete.
- [x] Add focused tests for retry limits and backup fallback.
- [x] Update `req.txt` with provider-reliability requirements and acceptance
      criteria, then run the targeted tests.

# Free model rotation

- [x] Add ordered Gemini and Groq text-generation model allowlists, configurable
      with comma-separated secret/environment values.
- [x] Try the next allowlisted model after empty, invalid, or failed output,
      retaining transient retries and cross-provider fallback.
- [x] Add regression coverage for ordered model rotation and run provider tests.
- [x] Update `req.txt` with the allowlist configuration and fallback behavior.

# Provider and model selection

- [x] Add sidebar model selection for the selected Gemini/Groq provider.
- [x] Run only the selected model, retaining its single transient/empty retry.
- [x] Display context-window capacity and plan-specific rate-limit information.
- [x] Add tests for selected-model-only behavior and verify the Q&A call path.
- [x] Update `req.txt` with the selection, latency, and capacity requirements.

# UI Enhancement TODO (no core-logic changes)

Goal: improve visual design, print output, and report rendering of ResolveAI
without touching the LangGraph workflow, agents, LLM providers, extraction,
chunking/retrieval, storage schema, or PDF-export logic.

- [ ] T1. Create `assets/theme.css` — global theme: fonts, colors, header,
      sidebar, buttons, tabs, metrics, expanders, alerts, dataframes.
- [ ] T2. Create `assets/print.css` — browser print/PDF styles: hide chrome
      (sidebar, uploader, buttons), force tabs/expander content visible,
      clean typography, page-break rules.
- [ ] T3. Update `.streamlit/config.toml` with a matching `[theme]` block.
- [ ] T4. Add `services/ui.py` — presentation-only helpers:
      severity badges, key-details table renderer, action-plan card,
      verification card, Q&A citation highlighting, markdown+CSS injector.
- [ ] T5. Refactor `app.py` view layer only:
      hero header, status banner instead of raw warning, provider/history
      sidebar cards, upload status card, progress steps during analysis,
      styled metric row, richer clause/risk cards, formatted tables,
      action plan with Now/Next/Later grouping, styled Q&A answers,
      "Print this report" button, footer disclaimer.
- [ ] T6. Smoke-test import + Streamlit run (headless) to verify no errors.
- [ ] T7. Update `req.txt` with new UI requirements (FR-8 styling, FR-9 print)
      and revised acceptance criteria / file layout.

Explicitly NOT changed: workflows/graph.py, agents/*, llm/*, document/*,
services/storage.py, services/report.py, config/prompts.py, data schemas.
