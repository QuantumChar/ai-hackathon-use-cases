# Exercise 4: Explore a Washington public-service prototype with Copilot

**Outcome:** Run one local training example, use GitHub Copilot to plan and
implement a small improvement, test it, and review and save your work.
Choose one of the seven paths in the [exercise list](README.md#practice-paths)
or the table on the [repository home page](README.md). Each path has its own
step-by-step task and expected result.

Plan for up to 160 minutes including setup and a short demonstration. This is
an estimate, not a measured completion time. These examples use existing
starter code, but you create your own working copy and environment from
scratch. The core lab creates no Azure or Foundry resources.

**You need:** an approved GitHub account and Copilot access, Git, VS Code with
Copilot Chat, and network access to clone the repository. Python paths also
need Python 3.14 and access to an approved Python package feed; the locked
training environment has been tested on Windows. The
[.NET path](DotNet-Virtual-Citizen-Assistant/README.md) requires the .NET 10 SDK.
Public forks are public: use only fictional or
public information and never put secrets in prompts, files, or commits.

## 1. Create your own working copy

1. Sign in to GitHub and open the
   [Washington fork](https://github.com/QuantumChar/ai-hackathon-use-cases).
   Select **Fork**, choose an approved account, and select **Create fork**.
   If you already have a fork, ask a coach to help check its starting state;
   do not overwrite existing work.
2. On **your fork**, select **Code > HTTPS** and copy the URL. In VS Code,
   open the Command Palette, choose **Git: Clone**, paste the URL, choose a
   writable folder, and open the cloned folder. Open a terminal in VS Code.
3. Confirm that the URL printed by `git remote -v` belongs to your fork, not
   the shared workshop repository. Then create a branch:

   ```powershell
   git switch -c wa-training-exercise
   ```

   If the branch already exists, choose a different name; do not overwrite it.
4. Open Copilot Chat and ask:

   ```text
   Read WA-STATE-LAB.md and the README for my chosen exercise. Explain the
   setup commands and identify the files and tests involved. Do not edit,
   install, commit, or deploy anything yet.
   ```

## 2. Set up Python once

For a Python path, run these commands **from the cloned repository root**.
The first two commands should print versions. Stop and ask a coach if a tool
or package feed is unavailable.

Windows PowerShell:

```powershell
python --version
git --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-training.txt
$env:USE_MOCK_SERVICES = "true"
```

macOS/Linux terminal:

```bash
python3 --version
git --version
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements-training.txt
export USE_MOCK_SERVICES=true
```

The environment and dependencies are local to your working copy. They require
no Azure sign-in. In the project instructions, macOS/Linux users replace
`..\.venv\Scripts\python.exe` with `../.venv/bin/python` and use `/` in paths.
Do not install packages or create cloud resources simply because Copilot
suggests them. The .NET path can skip this Python setup.

## 3. Choose and complete one path

Open the exercise table on the [home page](README.md), select one project,
and follow its **Run**, **Plan and improve**, and **Test** steps. The commands
in each project assume the terminal is in that project's folder. Read the
expected output and open the actual files Copilot identifies.

Ask Copilot to propose a plan before allowing edits. Review the plan, then
explicitly ask it to implement the small change and focused tests. Check the
official source yourself where one is provided. If a command fails, share
the error with Copilot or a coach; do not claim a failed demo or test passed.

## 4. Review and save your work

1. Run the tests listed in your chosen project. Read the result; a passing test
   does not establish safety, accessibility, or policy compliance.
2. Ask Copilot:

   ```text
   Review my changes for incorrect Washington claims, invented sources,
   exposed data, missing tests, and statements that imply the training mock
   is a real service. Explain any concerns and do not make further edits.
   ```

3. In VS Code **Source Control**, review each change and stage only the
   intended source and test files. Do not stage `.env`, databases, virtual
   environments, `bin`, or `obj` files. Some upstream .NET build outputs are
   already tracked and may appear as changes: leave those unstaged. Do not
   use **Stage All** or `git add .`.
4. Commit on your branch, push it to **your own fork**, and open a pull
   request targeting your fork's default branch. The VS Code Source Control
   view or GitHub website can guide you; ask a coach if authentication blocks
   you. Do not open a PR to the original repository as part of this lab.

## 5. Show and discuss

Show the starting output, your change, test result, and pull request. Explain
which source is official, which output is fictional, and one limitation that
would need review before a real agency pilot. If blocked, show the last
verified checkpoint instead.

**Presenter notes:** Rehearse a blank-machine fork, package installation,
demo, and PR flow before the event; verify account/fork policies and Copilot
access. Explain that no Azure resources or live model are used in these core
paths. For the .NET path, verify the .NET 10 SDK and NuGet feed.
Time estimates and support needs have not been tested with a junior developer.
