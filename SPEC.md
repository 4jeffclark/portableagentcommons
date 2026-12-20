# PAC archive specification

This file is the **archive** specification only. It describes how Portable Agent Commons **instances** travel as a bundle. The workspace contract is [`pasw/SPEC.md`](pasw/SPEC.md). Pack behavior lives in [`pabs/`](pabs/).

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

## Extensions

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Do **not** ship a bare `.pac` file. That extension is widely used for Proxy Auto-Config.

A PABS pack (`{packId}.pabs/`) or a PASW workspace tree **MAY** be copied **without** an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed/transported as one file.

## Manifest naming

Archive root index file:

```text
pac.manifest.yaml
```

YAML on disk. This name identifies the bundle as a PAC archive (umbrella PAC, not a `PAC*` subspec).

Field schema: [`pasw/schemas/pac.manifest.schema.json`](pasw/schemas/pac.manifest.schema.json) (`pacVersion: "0.1"`). A PASW **workspace** uses the same filename at the storage root with `kind: pasw-workspace` (see [`pasw/SPEC.md`](pasw/SPEC.md)). A PAC **archive** uses `kind: archive`.

Archive example (placeholders only):

```yaml
pacVersion: "0.1"
kind: archive
instances:
  pabs:
    - hello-world.pabs
  pasw:
    - example-workspace.pasw
```

Packed PASW folders use the `.pasw` suffix. A live storage-root display name may still be `example-workspace.pac`. Those are different forms of the same workspace. Workspace display name is `pac.manifest.yaml` `name`. Unpacked example: [`examples/example-archive/`](examples/example-archive/).

Workspace manifests (`kind: pasw-workspace`) use the field set in [`pasw/SPEC.md`](pasw/SPEC.md) and [`pasw/schemas/pac.manifest.schema.json`](pasw/schemas/pac.manifest.schema.json). Copy-ready file: [`pasw/templates/pac.manifest.yaml`](pasw/templates/pac.manifest.yaml).

A storage-root display name **MAY** end in `.pac`. That is a folder name, not a bare `.pac` archive file.

## What a PAC archive may contain

At archive root, after decompressing:

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.yaml` | Yes, when using the archive form | Index; `kind: archive` |
| `{packId}.pabs/` | Optional | One or more PABS pack instances ([`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)) |
| `{id}.pasw/` or a PASW storage-root tree | Optional | PASW instance ([`pasw/SPEC.md`](pasw/SPEC.md)) |
| `README.md` | Optional | Human index; not execution authority |

An archive **MAY** contain only PABS instances, only a PASW instance, or both. It **MUST NOT** rely on a bare `.pac` filename for identification.

Execution copies of PABS packs remain read-only behavior trees. Durable user data stays in `{userDatastore}` / PASW `projects.root` folders (default `Projects/`), not inside the pack instance.
