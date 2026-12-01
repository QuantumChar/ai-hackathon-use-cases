# Constituent services: Washington source routing

**Goal:** Use Copilot to recognize an alternate way of asking about Washington
Basic Food and return the existing official source. This is a fixed-response
mock, not a deployed agent, live model, eligibility determination, or support
queue. Confidence values and referrals are simulated.

First complete [shared setup](../WA-STATE-LAB.md). From the repository root in
Windows PowerShell:

```powershell
cd .\Constituent-Services-Agent
..\.venv\Scripts\python.exe demo.py
```

The demo shows Basic Food, a Washington license source, a simulated referral,
and an Apple Health example. At the interactive prompt type `y`, enter
`How do I find food assistance?`, then type `quit`. The baseline falls back
to general WA.gov guidance instead of the Basic Food source.

## Plan and improve

In Copilot Chat, select this repository as context and ask:

```text
Trace the interactive question through demo.py, ConstituentAgent, and
MockFoundryIQKnowledgeBase. Plan the smallest change so "food assistance"
uses the existing Basic Food response and DSHS source, while unrelated
questions still receive the existing fallback. Cite the files and propose
focused tests. Do not invent eligibility rules, fees, contacts, or quotes.
Do not edit yet.
```

Review the plan, then ask Copilot to implement it and its tests. Re-run the
demo: the same food-assistance question should now return the existing Basic
Food guidance and identify DSHS as the source. Open the DSHS URL printed in
the automated demo and verify the current information yourself.

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests\unit\test_constituent_agent.py tests\unit\test_knowledge_service.py tests\unit\test_routes.py
```

Check that the new and existing tests pass, including the unknown-question
fallback. Review the response and citation in the changed files, then return
to [the shared review and save steps](../WA-STATE-LAB.md#4-review-and-save-your-work).
