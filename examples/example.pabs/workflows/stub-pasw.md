# Workflow — stub-pasw

Create a compliant PASW workspace skeleton.

## Steps

1. Run `skills/load-standard`.
2. Ask only for the workspace name and description.
3. Write `README.md` with the description, and an `AGENTS.md` for workspace rules.
4. Create `Archive/` at the workspace root.
5. Create the four platform adapter stubs: `AGENTS.GrokBot.md`, `AGENTS.GrokBuild.md`, `AGENTS.GrokWeb.md`, and `AGENTS.GeminiWeb.md`.
6. Each adapter stub has a heading, a line saying it is that platform adapter, and the sentence saying it follows the Portable Agent Commons authoring spec.
7. Do not create a workspace manifest.
8. Run `skills/validate` on what this workflow produced. Report errors and warnings.
