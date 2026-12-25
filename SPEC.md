# Portable Agent Commons (PAC) Specification

## Purpose and scope

Portable Agent Commons (PAC) is the namespace, discovery, and composition contract for portable agent building blocks. It specifies first-party `PA*` member standards, adopted third-party standards composed by reference, Multi-PAC composition, and optional archive packaging on storage collaborators already control. Humans and their agents share project context, memory, personas, and reusable workflows across vendors: one person across their own tools, or several humans each bringing agents from the platforms they already use.

PAC specifies files, composition, and packaging. Member standards specify workspace and pack contracts.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

## Namespace and member standards

First-party member-standard names **MUST** be four letters starting with **PA**. They **MUST NOT** use a `PAC*` prefix.

### First-party `PA*` member standards

| Standard | Contract | Role |
| --- | --- | --- |
| **PASW** | [`pasw/SPEC.md`](pasw/SPEC.md) | Shared workspaces used by hosted agents, private agents, and humans |
| **PABS** | [`pabs/standard/`](pabs/standard/) | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |

### Adopted third-party standards

PAC composes external contracts **by reference**. It **MUST NOT** fork, duplicate, or re-host those contracts.

Current adopted third-party standard: [Agent Skills](https://agentskills.io/specification). PABS `layer1-skills/` and PASW `Skills/<skill-name>/` use that specification as the skill format.

Additional third-party standards slot in by **reference** from a `PA*` spec or an adapter.

### Informative adapters

Platform and storage bindings live under [`pasw/adapters/`](pasw/adapters/).

## Multi-PAC

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PAC instance. A mounted PAC **MAY** be owned by the session's user, by another person, or by a team. It **MAY** expose PASW workspace units, PABS packs, or any combination of standard units.

A **project or team PAC** is a shared workspace among human collaborators. Each human appears on that PAC's `roster.csv` and **MAY** bring agents on the platforms they already use. The PAC Owner governs sharing, roster, and framework files. Per-participant instance state lives under `Personas/<line>/<participant_id>/`. Collaborators keep their own vendors and subscriptions.

A **private PAC** (personas, private projects, personal skills) **MAY** stay unmounted from a shared room. Collaborators keep those private PACs on their own storage and mount them only in sessions that list them.

A PAC **MAY** travel as a PAC archive.

### Composable building blocks

Each PAC declares whichever standard units it holds. Those units **MAY** include PASW workspace entries (`Projects`, `Personas`, `Skills`, and the other root entries in [`pasw/SPEC.md`](pasw/SPEC.md)), PABS packs, or any combination of standard units. There is no partial-PAC category. Settled content (an owner's private agent personas, a shared skills library) **MAY** live in one PAC and be mounted into a session without repeating it across workspaces.

### Superset of symbols

An agent that mounts multiple PACs in a session works with the **union** (superset) of all symbols those PACs expose (`Projects`, `Personas`, `Skills`, PABS packs, and any other declared standard units).

### No PAC dependencies

Every PAC remains completely independent and **MUST NOT** reference or depend on another PAC. Composition **MUST** happen only at the participant's adapter pointer, which lists the PACs to mount for that session. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

### Scope-based precedence

| Scope | Governs |
| --- | --- |
| Each PAC's root `AGENTS.md` | Writes, archiving, and access inside that PAC's own folder |
| The working PAC | Project rules and project memory |
| The persona PAC | Persona voice and private agent memory |

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona line in use.

### Sovereignty and privacy

Only explicitly mounted PACs are in scope for a session. A collaborator **MAY** mount a project or team PAC owned by another person or team while leaving private persona and project PACs unmounted. Sovereignty remains strict against unmounted PACs. `sensitivity: private` project facts stay inside their project; they **MUST NOT** leak into shared persona memory.

Multi-PAC composition is a conceptual target under iteration. The active wire schema remains `pacVersion: "0.1"` (single-root validation) pending a future `pacVersion: "0.2"` refactor.

## Transport and archive packaging

A PABS pack (`{packId}.pabs/`) or a PASW workspace tree **MAY** be copied **without** an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed/transported as one file.

### Extensions

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Do **not** ship a bare `.pac` file. That extension is widely used for Proxy Auto-Config.

### Manifest naming

Archive root index file:

```text
pac.manifest.yaml
```

YAML on disk. This filename is the archive index.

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

### What a PAC archive may contain

At archive root, after decompressing:

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.yaml` | Yes, when using the archive form | Index; `kind: archive` |
| `{packId}.pabs/` | Optional | One or more PABS pack instances ([`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)) |
| `{id}.pasw/` or a PASW storage-root tree | Optional | PASW instance ([`pasw/SPEC.md`](pasw/SPEC.md)) |
| `README.md` | Optional | Human index; execution authority is the manifests and member-standard files |

An archive **MAY** contain only PABS instances, only a PASW instance, or both. It **MUST NOT** rely on a bare `.pac` filename for identification.

Execution copies of PABS packs remain read-only behavior trees. Durable user data stays in `{userDatastore}` / PASW `projects.root` folders (default `Projects/`), not inside the pack instance.
