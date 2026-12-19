# PAC archive (container)

Short specification for how Portable Agent Commons **instances** travel as an archive. Subspec behavior lives in [`pabs/`](pabs/) and [`pasw/`](pasw/). This file only describes the bundle.

## Extensions

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Do **not** ship a bare `.pac` file. That extension is widely used for Proxy Auto-Config.

A PABS pack (`{packId}.pabs/`) or a PASW workspace tree may be copied **without** an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed/transported as one file.

## Manifest naming

Archive root index file:

```text
pac.manifest.yaml
```

YAML on disk. This name identifies the bundle as a PAC archive (umbrella PAC, not a `PAC*` subspec).

Field schema for `pac.manifest.yaml` is **TBD - confirm against live workspace** (no published archive instance existed in the source repos). Until that schema is confirmed, the file SHOULD at least name the contained instances so a consumer can find them without crawling:

```yaml
# Illustrative only — field set not confirmed
pacVersion: "0.1"          # TBD - confirm against live workspace
kind: archive              # TBD - confirm against live workspace
pabs:                      # optional list of pack directory names
  - hello-world.pabs
pasw:                      # optional list of workspace directory names
  - myfirstprojects.pac    # live Drive exemplar display name; packed {id}.pasw/ still TBD
```

Do not treat the block above as a validator contract. The live Drive folder is named `myfirstprojects.pac`; that is a folder display name, not a bare `.pac` archive file.

## What a PAC archive may contain

At archive root, after decompressing:

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.yaml` | Yes, when using the archive form | Index; see above |
| `{packId}.pabs/` | Optional | One or more PABS pack instances ([`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)) |
| PASW instance tree | Optional | Today the live workspace is a Drive folder named `myfirstprojects.pac/`, not a `{id}.pasw/` directory. On-disk `.pasw` packaging is **TBD - confirm against live workspace**. |
| `README.md` | Optional | Human index; not execution authority |

An archive MAY contain only PABS instances, only a PASW instance, or both. It MUST NOT rely on a bare `.pac` filename for identification.

Execution copies of PABS packs remain read-only behavior trees. Durable user data stays in `{userDatastore}` / PASW project folders, not inside the pack instance.
