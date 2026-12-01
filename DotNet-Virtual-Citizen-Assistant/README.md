# .NET virtual assistant: show missing source links

**Goal:** Use Copilot to improve the way a local ASP.NET training app shows
missing source information. It uses mock search and chat, not a deployed
agent or live model.

**Runtime warning:** This inherited sample targets **.NET 9**, which reached
end of support on November 10, 2026. Run it only if your organization
approves an isolated training exception and the required SDK/runtime and
NuGet feed are available. Otherwise choose the [Python virtual assistant](../Virtual-Citizen-Assistant/README.md).
The [main workshop's separate .NET upgrade path](https://github.com/QuantumChar/WA-State-Mod-Days-Track3)
starts from a different sample.

## Run

Complete the working-copy steps in [the shared guide](../WA-STATE-LAB.md#1-create-your-own-working-copy).
With an approved exception, open a terminal at the repository root:

```powershell
cd .\DotNet-Virtual-Citizen-Assistant
dotnet --version
dotnet test .\VirtualCitizenAgent.sln
dotnet run --project .\VirtualCitizenAgent
```

The SDK may restore packages from NuGet. Open the localhost URL printed by
the app, select **Search**, and search for `parking`. Open the local parking
example: it has no source URL because local rules vary. Stop the app with
`Ctrl+C` before running tests again. Do not configure cloud credentials.

## Plan and improve

Ask Copilot:

```text
Trace the mock parking document in SearchService.cs to the document details
view. Plan a small change that displays "Source URL not provided" when the
document has no URL, while retaining the existing View Original link when a
URL exists. Add an end-to-end test for the parking document and preserve the
Washington license source. Do not invent a local agency URL or policy.
Do not edit yet.
```

Review the plan, then authorize the view change and focused test. Re-run
the app and confirm the parking page shows the missing-source message.

## Test and review

```powershell
dotnet test .\VirtualCitizenAgent.sln
```

Confirm the new and existing tests pass. Building this inherited project
modifies some already tracked `bin` and `obj` files; **leave them unstaged**
and stage only your source and test edits. Return to [shared review and save](../WA-STATE-LAB.md#4-review-and-save-your-work).
