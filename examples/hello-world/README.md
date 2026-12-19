# Hello World PABS

Minimal PABS pack: a capability stack that produces a greeting report for a named recipient.

## Pack

| Pack | Entry |
| --- | --- |
| [hello-world.pabs/](hello-world.pabs/) | [`pack.pabs.yaml`](hello-world.pabs/pack.pabs.yaml) |

## Try it

- *Run hello world for Alice.*
- *Run hello world for Bob with a friendly sign-off and welcome banner.*

Report assembly (`Report.md` structure and Inputs Resolved appendix) is agent responsibility; the core skill produces greeting text only.

## PABS standard (execution agents)

Read in order from this repository:

1. [Authoring standard](../../pabs/standard/pabs-authoring.md)
2. [Execution guide](../../pabs/standard/pabs-execution.md)
3. [Post-run checklist](../../pabs/standard/post-run-checklist.md)

Then consume this pack’s manifests and referenced layer artifacts.

To run this pack inside a PASW project, follow [`../hello-world-in-pasw/README.md`](../hello-world-in-pasw/README.md).

## Authors

Validate manifests after changes:

```bash
pip install -r ../../pabs/standard/requirements.txt
python ../../pabs/standard/validate-manifests.py \
  hello-world.pabs/pack.pabs.yaml \
  hello-world.pabs/layer3-playbooks/hello-world/hello-world.pabs.yaml
```
