# Exercise 4: Washington public-service assistant with Copilot

**Goal:** Explore and improve a constituent-services prototype using GitHub
Copilot. The starter includes one Washington driver's-license renewal example
linked to the [Washington Department of Licensing](https://dol.wa.gov/driver-licenses-and-permits/renew-or-replace-driver-license/renew-driver-license).
You will trace the mock, add a safe response for an unsupported question, test
it, and review your changes. The example uses fixed responses, **not a live
Foundry agent or an AI model**.

**Safety:** Training only; no real resident information, credentials, decisions
or production deployment. The other upstream scenarios and the original system
prompt still reference New York. Do not treat them as Washington guidance.
Verify official sources and engage agency experts before any real-world use.
Confidence values are simulated, not evidence that an answer is correct.

**Time:** Up to 160 minutes including setup; no timed rehearsal has been
completed. **Needs:** GitHub and Copilot, VS Code, Git, Python 3.11+ and access
to approved Python package feeds. No Azure resource or pre-created workspace is
required. Public GitHub forks are public: do not put private material in them.
If account policy blocks a fork or local installation, ask a coach.

## 1. Create your own working copy (20 minutes)

1. Sign in to GitHub. From the
   [WA fork](https://github.com/QuantumChar/ai-hackathon-use-cases), select
   **Fork > Create fork** under your approved account. If GitHub reports that
   you already have a fork, open your existing fork and ask a coach to check
   its starting version. Do not write to the shared workshop fork.
2. On your fork, choose **Code > HTTPS** and copy the URL. In VS Code use
   **Git: Clone**, paste the URL, choose a writable folder and **Open** it.
   Open `WA-STATE-LAB.md` and Copilot Chat in that folder.
3. Ask Copilot:

   ```text
   Read WA-STATE-LAB.md. Check Python, Git and my repository origin without
   changing files. Confirm whether my origin is my own fork, not QuantumChar's.
   List missing dependencies and explain the commands below. Do not install,
   edit, commit or deploy anything yet.
   ```

## 2. Run and understand the mock (30 minutes)

Open a VS Code terminal in the repo root. Review the commands before running;
on Windows PowerShell:

```powershell
cd .\Constituent-Services-Agent
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demo.py
```

For macOS/Linux, use `python3`, then `.venv/bin/python -m pip install -r
requirements.txt` and `.venv/bin/python demo.py`. Type `n` when the demo offers
interactive mode. The script runs both the Washington license example and
**unadapted New York** examples; note the difference. If package installation
fails, record the error and ask a coach; do not claim the demo ran.

Ask Copilot:

```text
Trace the driver's-license question from demo.py through ConstituentAgent to
MockFoundryIQKnowledgeBase. Cite actual files and explain why this is a fixed
mock rather than a live model. Identify the WA citation, any remaining NY
content, and what the calculated confidence does and does not prove. No edits.
```

Open the files and official source yourself. Record one limitation in your notes.

## 3. Plan and improve (45 minutes)

Ask Copilot to propose a small change before editing:

```text
In this training fork, plan a safe mock response for a question outside the
Washington driver's-license example. It must say that the prototype cannot
answer and direct the user to an appropriate official source for verification;
do not make up eligibility, fees, contacts, quotes or agency decisions.
Show the affected files and tests. Preserve the WA license response. Use no
new dependencies or Azure resources. Wait for my review before making changes.
```

Review the plan, then authorize the bounded changes. Treat the upstream New York
responses as training examples, not Washington facts. Add or update a test for
the behavior you changed. Ask Copilot to explain each change; reject any
unsupported claim or invented citation.

## 4. Test, review and save (40 minutes)

With the same environment and terminal still in `Constituent-Services-Agent`:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest pytest-asyncio
.\.venv\Scripts\python.exe -m pytest tests\unit\test_constituent_agent.py -q
```

On macOS/Linux substitute `.venv/bin/python` and forward slashes. Review the
actual output and correct failures; green tests are not compliance approval.
Ask Copilot for a review of the diff and source claims. A person reviews the
changes, then commit them to a new branch in **your own fork**, push, and open
a pull request against that fork's default branch. Use the GitHub UI if the
CLI is unavailable. Never open a PR against Sean's repository for this exercise.

## 5. Show your outcome (25 minutes)

Show the WA example and official source, your reviewed change, test output and
pull request. Explain the remaining New York material and why mock responses
are not a deployed agent. If blocked, show the last verified checkpoint instead.
Discuss privacy, accessibility, human review and maintenance before any pilot.

**Coaches:** Rehearse on a blank lab, including fork policy, Python installation,
package-feed access and runtime compatibility. The large inherited dependency
set may exceed the timebox; have an approved alternate path. Azure/Foundry
integration and deployment are separate stretch work, not the core outcome.
