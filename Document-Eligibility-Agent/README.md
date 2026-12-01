# Document processing: fictional Washington training data

**Goal:** Use Copilot to improve how a mock document-processing pipeline
displays fictional sensitive fields. The demo fabricates documents and
extractions; it does not read an actual inbox, perform live OCR, decide
eligibility, or prove that sensitive data is protected in every API.
Never use real documents or personal information.

Complete [shared setup](../WA-STATE-LAB.md), then run from the repository root
in Windows PowerShell:

```powershell
cd .\Document-Eligibility-Agent
..\.venv\Scripts\python.exe demo.py
```

Expected: a Washington training notice, fictional document metadata,
extracted fields, and illustrative validation results. Values and confidence
scores are simulated. The `sample_documents` folder describes placeholders,
not actual PDFs.

## Plan and improve

Ask Copilot:

```text
Trace how demo.py calls Extraction.get_display_value in
src/models/extraction.py. Plan a change so is_pii=True returns
"[REDACTED]" when include_pii=False, even if a caller supplied a display
value containing the full fictional value. Keep non-PII and
include_pii=True behavior unchanged. Identify existing tests to update and
add focused tests with invented values only. Explain why this single display
change does not secure raw fields or every API. Do not edit yet.
```

Review the plan and authorize the edits and tests. Run the demo again and
inspect an affected fictional field; it should display `[REDACTED]`. Do not
claim that the training app is safe for real personal data.

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests\unit
```

Review the changed tests and code, including the existing authorized and
non-PII cases. Return to [shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
