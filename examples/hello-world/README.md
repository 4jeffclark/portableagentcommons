# Hello World PABS

Distribution repo for the **Hello World** PABS stack — a minimal capability stack that produces a greeting report for a named recipient.

## Pack

| Pack | Entry |
| --- | --- |
| [hello-world.pabs/](hello-world.pabs/) | [`pack.pabs.yaml`](hello-world.pabs/pack.pabs.yaml) |

## Try it

- *Run hello world for Alice.*
- *Run hello world for Bob with a friendly sign-off and welcome banner.*

Report assembly (`Report.md` structure and Inputs Resolved appendix) is agent responsibility; the core skill produces greeting text only.

## PABS standard (execution agents)

Read in order from the [PABS Standards Workbench](https://github.com/4jeffclark/portableagentcommons):

1. [Authoring standard](https://github.com/4jeffclark/portableagentcommons/blob/main/pabs/standard/pabs-authoring.md)
2. [Execution guide](https://github.com/4jeffclark/portableagentcommons/blob/main/pabs/standard/pabs-execution.md)
3. [Post-run checklist](https://github.com/4jeffclark/portableagentcommons/blob/main/pabs/standard/post-run-checklist.md)

Then consume this repo's pack manifests and referenced layer artifacts.

## Authors

Validate manifests after changes (from a clone of [pabs](https://github.com/4jeffclark/portableagentcommons)):

```bash
pip install pyyaml jsonschema
python /path/to/portableagentcommons/pabs/standard/validate-manifests.py \
  hello-world.pabs/pack.pabs.yaml \
  hello-world.pabs/layer3-playbooks/hello-world/hello-world.pabs.yaml
```

## About

Published from the [PABS Standards Workbench](https://github.com/4jeffclark/portableagentcommons) reference instance.
