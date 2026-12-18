# JSON response handling fix

- [x] Treat empty model responses as provider failures so the configured backup can run.
- [x] Make JSON parsing report empty or malformed model output clearly.
- [x] Add focused tests for empty responses, valid JSON, and fenced/prose-wrapped JSON.
- [x] Update `req.txt` with the revised provider fallback and JSON parsing behavior.

# Report controls, sidebar contrast, and Q&A formatting

- [x] Fix the report print control so it reliably opens the browser print dialog.
- [x] Check the PDF download control and correct its visible enabled/disabled styling.
- [x] Improve sidebar selectbox text and dropdown contrast against the dark sidebar.
- [x] Render Q&A Markdown formatting correctly while preserving safe citation highlighting.
- [x] Verify the UI changes and mark this section complete.

# Document Q&A calculations

- [x] Let Q&A answer straightforward calculations derived from retrieved document facts.
- [x] Retrieve monthly-rent passages for daily-rent questions.
- [x] Explain the calculation, cite its source amount, and state assumptions.
- [x] Add regression tests for retrieval and calculation guidance.
- [x] Update Q&A requirements and verify the focused tests.

# Readable PDF report

- [x] Render report dictionaries and lists as readable sections, tables, and action items instead of raw representations.
- [x] Preserve escaping and all required report sections.
- [x] Add a PDF text regression test for formatting and key report contents.
- [x] Update PDF export requirements and verify the generated PDF.

# Plain-language Q&A calculations

- [x] Instruct Q&A to state calculated results in plain language without equations or LaTeX.
- [x] Remove displayed LaTeX equation lines from model answers as a fallback.
- [x] Add a regression test using the reported rent-calculation answer.
- [x] Update Q&A requirements and run the test suite.
