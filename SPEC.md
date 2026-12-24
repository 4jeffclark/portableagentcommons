# PAC archive specification

This file is the **archive** specification. It describes how Portable Agent Commons **instances** travel as a bundle, and the Multi-PAC composition model. The workspace contract is [`pasw/SPEC.md`](pasw/SPEC.md). Pack behavior lives in [`pabs/`](pabs/).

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

## Multi-PAC

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PASW workspace instance. A PAC **MAY** travel as a PAC archive.

### Composable building blocks

Each PAC declares whichever standard units it holds (`Projects`, `Personas`, `Skills`, and the other root entries in [`pasw/SPEC.md`](pasw/SPEC.md)). There is no partial-PAC category. Settled content (an owner's private agent personas, a shared skills library) **MAY** live in one PAC and be mounted into a session without repeating it across workspaces.

### Superset of symbols

An agent that mounts multiple PACs in a session works with the **union** (superset) of all symbols those PACs expose (`Projects`, `Personas`, `Skills`).

### No PAC dependencies

Every PAC remains completely independent and **MUST NOT** reference or depend on another PAC. Composition **MUST** happen only at the user-tailored adapter pointer, which lists the PACs to mount for that session. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

### Scope-based precedence

| Scope | Governs |
| --- | --- |
| Each PAC's root `AGENTS.md` | Writes, archiving, and access inside that PAC's own folder |
| The working PAC | Project rules and project memory |
| The persona PAC | Persona voice and private agent memory |

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona line in use.

### Sovereignty and privacy

Only explicitly mounted PACs are in scope for a session. Sovereignty remains strict against unmounted PACs. `sensitivity: private` project facts stay inside their project; they **MUST NOT** leak into shared persona memory.

Multi-PAC composition is a conceptual target under iteration. The active wire schema remains `pacVersion: "0.1"` (single-root validation) pending a future `pacVersion: "0.2"` refactor.
