# Knowledge hub: cite Washington sources honestly

**Goal:** Use Copilot to improve a citation-completeness check. The demo uses
fictional agency documents, mock identities and permissions, and a public
Washington Basic Food source. It does not connect to live Entra
authentication, prove access controls, or establish audit compliance.

Complete [shared setup](../WA-STATE-LAB.md), then run from the repository root
in Windows PowerShell:

```powershell
cd .\Inter-Agency-Knowledge-Hub
..\.venv\Scripts\python.exe demo.py
```

Expected: a cross-agency mock search, fictional permission examples, and a
Basic Food source. Missing source metadata is shown as not provided. The demo
creates a local training SQLite database at `data\wa-training-audit.db`; do
not stage it or use real data.

## Plan and improve

Ask Copilot:

```text
Trace an IndexedDocument through CitationBuilder and its validate_citation
method. Plan a small change that reports "Missing version" when a source
version is not supplied and does not report it for a supplied fictional
version. Add focused tests for both cases and keep unknown dates and URLs
explicit rather than inventing them. Explain that a complete citation does
not prove a source is accurate or a system compliant. Do not edit yet.
```

Review the plan, then authorize the code and tests. Check the
[DSHS Basic Food page](https://www.dshs.wa.gov/family-food-and-housing-services/food-assistance/basic-food-benefits);
the example does not assert an unverified publication date or version.

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -o addopts= -q tests\unit
```

The `-o addopts=` option disables upstream coverage defaults for the minimal
training environment. Review the new missing-version tests and return to
[shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
