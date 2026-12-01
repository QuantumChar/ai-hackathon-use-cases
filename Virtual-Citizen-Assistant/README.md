# Virtual assistant: search Washington public-source pointers

**Goal:** Use Copilot to improve a simple offline search of Washington source
pointers. This demo uses local JSON and keyword matching, not an AI model,
live search index, appointment system, or deployed Foundry agent.

Complete [shared setup](../WA-STATE-LAB.md), then run from the repository root
in Windows PowerShell:

```powershell
cd .\Virtual-Citizen-Assistant
..\.venv\Scripts\python.exe demo.py --query "Basic Food"
..\.venv\Scripts\python.exe demo.py --query "unrelatedxyz benefits"
```

Expected: the first search includes a DSHS Basic Food link. The second can
return unrelated results because the initial search accepts **any** matching
word. Check the official page yourself; the data contains pointers, not
complete eligibility guidance.

## Plan and improve

Ask Copilot:

```text
Trace search_documents in demo.py and its tests in test_wa_demo.py.
Plan a small change requiring every query word to occur in a document's
searchable text rather than accepting any one word. An empty query must
still return no results. Add a test that "unrelatedxyz benefits" returns
none and keep "Basic Food" returning the DSHS source. Explain the tradeoff
for users who misspell words. Do not edit yet.
```

Review the plan, then authorize the code and test. Repeat both commands:
`Basic Food` should still show DSHS, while the unrelated query should report
no matching training documents.

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -q test_wa_demo.py
```

Review the code and tests, then return to [shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
The inherited Semantic Kernel/Azure integration is separate from this offline
exercise and has not been validated against live services.
