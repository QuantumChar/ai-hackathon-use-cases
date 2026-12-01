# Washington public-service modernization exercises

Practice using GitHub Copilot to understand, improve, and test a public-service
prototype. This repository adapts [Sean Gayle's AI Hackathon Use Cases](https://github.com/msftsean/ai-hackathon-use-cases)
for Washington State. The scenarios can also be adapted for other states by
checking their official sources and replacing the Washington examples.

**Start with [the shared lab guide](WA-STATE-LAB.md)**, then choose one path:

## Practice paths

| Path | Practice | Starter |
|---|---|---|
| Constituent services | Route a question to a Washington source | [Python exercise](Constituent-Services-Agent/README.md) |
| Document processing | Improve redaction of fictional extracted data | [Python exercise](Document-Eligibility-Agent/README.md) |
| Emergency planning | Label a fictional scenario and its output | [Python exercise](Emergency-Response-Agent/README.md) |
| Inter-agency knowledge | Identify missing citation metadata | [Python exercise](Inter-Agency-Knowledge-Hub/README.md) |
| Policy review | Test a fictional text-matching rule | [Python exercise](Policy-Compliance-Checker/README.md) |
| Virtual assistant | Improve search of Washington source pointers | [Python exercise](Virtual-Citizen-Assistant/README.md) |
| Virtual assistant | Improve a source warning in an ASP.NET app | [.NET exercise](DotNet-Virtual-Citizen-Assistant/README.md) |

The six Python paths use local mock data; the .NET path uses mock services.
Copilot helps you plan, change, test, and review code. **The demos are not live
Foundry agents and do not call an AI model.** No Azure resource or pre-created
project is needed for the core exercise.

## Important boundaries

- **Training only:** use fictional or public information; never use real
  resident records, credentials, or confidential agency data in a public fork
  or Copilot prompts.
- The examples do not make eligibility decisions, route a real support
  request, provide emergency directions, or establish legal compliance.
  Confidence, permissions, recommendations, and scores are simulated.
- Check the linked official source for current information. Actual use needs
  agency-specific privacy, security, accessibility, legal, and operational
  review.
- The .NET sample targets **.NET 9, which is out of support**. Use it only
  with an approved isolated training exception; otherwise choose a Python
  path. It is not the .NET upgrade starter in the main workshop.
- Live Azure integrations and a timed junior-developer rehearsal have not
  been validated for this adaptation.

The nested [`ai-hackathon-use-cases/`](ai-hackathon-use-cases/README.md) copy,
[`specs/`](specs/README.md), and other marked historical materials retain
upstream New York content. They are preserved for attribution and context, not
the current Washington walkthrough. See the [original repository](https://github.com/msftsean/ai-hackathon-use-cases)
for its authorship; public visibility alone is not a license grant.
