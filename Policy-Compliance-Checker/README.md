# Policy review: fictional pattern matching

**Goal:** Use Copilot to add and test a simple text-matching example. The
checker applies illustrative rules to fictional text. A score or a match is
**not a legal, accessibility, security, or Washington compliance
determination**; a qualified person must review actual policy.

Complete [shared setup](../WA-STATE-LAB.md), then run from the repository root
in Windows PowerShell:

```powershell
cd .\Policy-Compliance-Checker
..\.venv\Scripts\python.exe demo.py
```

Expected: a training disclaimer, a fictional sample policy, pattern matches,
and a simulated score. A match can appear even when the surrounding text
describes a protective practice; inspect context rather than treating it as
a confirmed violation.

## Plan and improve

Ask Copilot:

```text
Trace how demo.py creates a custom ComplianceRule and uses
ComplianceEngine.analyze. Plan one additional fictional custom rule matching
the literal phrase "training-records-review" and add that phrase to the
demo's fictional text. Print the new rule's matches after re-analysis.
Add a focused unit test
showing the rule matches that phrase but not unrelated text. Label the rule
as a training example, not a legal requirement; do not invent a retention
period or Washington policy. Do not edit yet.
```

Review the plan, then authorize the edit and test. Run the demo again and
confirm the new example appears as a pattern match, not a legal conclusion.

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests\unit\test_compliance_engine.py
```

Review the two test cases and return to [shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
