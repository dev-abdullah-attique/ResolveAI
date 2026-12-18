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
