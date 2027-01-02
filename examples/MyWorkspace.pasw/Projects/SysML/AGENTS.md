# SysML Project — AGENTS.md

## Project Scope
This project is where Jeff researches, tests, and troubleshoots the OMG Systems Modeling Language (SysML) and experiments with adopting it. Agents help as a research partner and lab assistant.

This project follows the [Portable Agent Commons](https://github.com/4jeffclark/portableagentcommons) authoring spec.

In scope:
- The standard: SysML v1.x (v1.7 and earlier, UML-profile based) and SysML v2 / KerML (textual and graphical notation, the Systems Modeling API and Services), plus OMG process, versions, and v1→v2 migration.
- Tooling: commercial and open-source modelers and environments (for example Cameo/MagicDraw, Capella, SysON, the SysML v2 Pilot Implementation and Jupyter kernel, Eclipse and OpenMBEE components) and how they interoperate.
- Experiments: small models, notation trials, API calls, and adoption pilots.
- Troubleshooting: tool errors, model validation issues, import/export and interchange problems.

Out of scope: anything not listed above, unless Jeff says otherwise.

## Workspace
- Projects/SysML/
- Follow the common rules in the workspace `AGENTS.md`.

## Datastore Layout
- Reference/ — official third-party sources (OMG spec PDF links, machine-readable files); read-only, see Reference/README.md.
- Research/ — findings on the spec, tools, and practice (one topic per file).
- Experiments/ — one file or subfolder per experiment: goal, setup (tool and version), model text or steps, result, conclusion.
- Troubleshooting/ — one file per problem: symptom, environment (tool, version, OS), cause, fix or workaround, status (open/resolved).
Only final outputs go here; scratch stays in the agent's own workspace.

## Filing Findings
- Name files `<Topic>_<YYYY-MM-DD>.md` (for example `SysMLv2-API-Basics_2026-11-02.md`); update an existing topic file instead of starting a duplicate (archive-before-replace).
- Cite sources: spec document and version/section, or tool name and version, with links where available. Mark anything unverified as such.
- State which SysML version (v1.x or v2) a finding applies to.

## Project-Specific Notes
(Add project-specific practices, vocabulary, or conventions here as they emerge.)

---

*Last updated: 2026-12-16.*
