---
name: load-standard
description: Fetch and digest the current Portable Agent Commons spec, then confirm the format version to produce.
---

# Load standard

Shared first step of every PAC Manager workflow.

## Target version

PAC Manager targets the aligned format version `0.0-draft`, declared as `format_version` in its own `manifest.json` and as `TARGET_FORMAT_VERSION` in `assets/pac-lib/pac_lib/version_gate.py`.

The earlier published model (v0.2.2 and earlier, with `pacVersion` and `pac.manifest.json`) is older than the aligned model, even though its version number is numerically higher.

## Procedure

1. Fetch `SPEC.md` from https://github.com/4jeffclark/portableagentcommons on `main`, unless the user pins a tag. If a tag is pinned, fetch that tag instead.
2. Identify the spec's format version and compare it with PAC Manager's target:
   - If the spec is older, stop. Report that PAC Manager requires the aligned spec, and do not continue the workflow.
   - If the spec is newer, the spec wins. Report any mismatches, including the spec revision and the differing rules.
   - If the versions match, continue with that format version and report any mismatches, following the spec.
3. Read the standards the spec references, including agents.md and agentskills.io.
4. Digest the rules that apply to the unit being created or checked.
5. Confirm the format version this run will produce, as defined by the fetched spec.
6. If the spec cannot be fetched, stop and say what failed.
