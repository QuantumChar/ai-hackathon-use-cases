# Emergency planning: fictional Washington simulation

**Goal:** Use Copilot to add a clearly labeled fictional scenario to a local
training demo. All places, agencies, weather, routes, resource counts, and
recommendations are illustrative. **Never use this prototype for an actual
emergency.** The [Washington Emergency Management alerts page](https://mil.wa.gov/alerts)
is an official starting point; follow official instructions for real events.

Complete [shared setup](../WA-STATE-LAB.md), then run from the repository root
in Windows PowerShell:

```powershell
cd .\Emergency-Response-Agent
..\.venv\Scripts\python.exe demo.py
```

Expected: a fictional earthquake scenario, simulated weather and routes, and
a training-only notice. Numbers change because mock values are generated.
The mock is not a live forecast; the live forecast integration is not
implemented.

## Plan and improve

Ask Copilot:

```text
Trace the fictional scenario in demo.py to EmergencyResponseCoordinator and
EmergencyResponsePlan. Plan a second fictional flood scenario that prints
only its type and the plan's training_notice, without naming a real place
or presenting emergency directions. Propose a focused test that a flood plan
retains its training notice. Preserve existing behavior; do not add cloud
resources, real incident data, or claims of operational readiness. Do not
edit yet.
```

Review the plan and authorize the edits and test. Run the demo again. It
should identify the added scenario as fictional and show the warning
`Fictional simulation only. Do not use for emergency response.`

## Test and review

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests
```

Review the new test, the fictional inputs, and the warning. Return to
[shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
