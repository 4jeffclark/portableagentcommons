# Standard

Normative PABS standard files.

| File | Purpose |
| --- | --- |
| [`pabs-authoring.md`](pabs-authoring.md) | Authoring standard — layout, layers, execution outcomes |
| [`pabs-execution.md`](pabs-execution.md) | Execution guide — refresh, bind, run, verify (operational) |
| [`pre-run-checklist.md`](pre-run-checklist.md) | Contract checklist for pre-run refresh (workbench and pack) |
| [`post-run-checklist.md`](post-run-checklist.md) | Contract checklist for post-run self-verification |
| [`pack.manifest.schema.json`](pack.manifest.schema.json) | JSON Schema for `pack.pabs.yaml` |
| [`playbook.manifest.schema.json`](playbook.manifest.schema.json) | JSON Schema for `<playbook-id>.pabs.yaml` |
| [`validate-manifests.py`](validate-manifests.py) | Validate manifests and reference-instance layout (author/CI only) |
| [`requirements.txt`](requirements.txt) | Python dependencies for `validate-manifests.py` |

Manifests are **YAML on disk**; schemas are **JSON** for validation tooling.

Published packs in this commons repo: [`../../examples/`](../../examples/). Product guide: [`../documentation/pabs-workbench-guide.md`](../documentation/pabs-workbench-guide.md).

`pabsVersion: "0.1"` on manifests is the wire schema version. Document titles (`v0.2`, `v0.3`, `v0.4`) are independent document revisions.
