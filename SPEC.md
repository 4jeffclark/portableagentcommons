# Portable Agent Commons (PAC) Specification

## Scope

Portable Agent Commons (PAC) is the namespace, discovery, and composition contract for portable agent building blocks. It specifies first-party member standards, adopted third-party standards composed by reference, Multi-PAC composition, and optional archive packaging.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** in this document are to be interpreted as described in [RFC 2119](https://datatracker.ietf.org/doc/html/rfc2119).

## Member standards and third-party composition

### First-party member standards

| Standard | Contract | Role |
| --- | --- | --- |
| **PASW** | [`pasw/SPEC.md`](pasw/SPEC.md) | Shared workspaces used by hosted agents, private agents, and humans |
| **PABS** | [`pabs/standard/`](pabs/standard/) | Portable behavior packs (workflows, skills, overlays, playbooks, contracts) |

### Adopted third-party standards

PAC composes external contracts **by reference**. It **MUST NOT** fork, duplicate, or re-host those contracts.

Current adopted third-party standard: [Agent Skills](https://agentskills.io/specification). PABS `layer1-skills/` and PASW `Skills/<skill-name>/` use that specification as the skill format.

Additional third-party standards slot in by **reference** from a member standard or an adapter.

## Multi-PAC

A session **MAY** mount more than one PAC. Each mounted PAC is a complete, independent PAC instance. A mounted PAC **MAY** be owned by the session's user, by another person, or by a team. It **MAY** expose PASW workspace units, PABS packs, or any combination of standard units.

A PAC **MAY** travel as a PAC archive.

### Adapter startup contract

The participant's **adapter** is a user-authored prompt or configuration entry point. It **MUST** supply:

| Input | Required | Role |
| --- | --- | --- |
| Mounted PAC locators | Yes | Storage roots or equivalent locators for every PAC this session mounts |
| `participant_id` | Yes, on each mounted PAC that uses a roster | This participant's identity on that PAC |
| Persona line | When that participant uses a persona | Selects the persona line in use |
| Working project | No | Usual project as working focus |

The agent **MUST** resolve each mounted PAC from those locators, then follow that PAC's member-standard start order. A named working project **MUST NOT** be treated as an access limit.

Composition **MUST** happen only at this adapter. Every PAC remains independent and **MUST NOT** reference or depend on another PAC. Shared or public PACs **MUST NOT** reveal private PAC names or paths.

### Composable building blocks

Each PAC declares whichever standard units it holds. Those units **MAY** include PASW workspace units, PABS packs, or any combination of standard units. There is no partial-PAC category.

### Superset of symbols

An agent that mounts multiple PACs in a session works with the **union** (superset) of all symbols those PACs expose.

### Scope-based precedence

| Scope | Governs |
| --- | --- |
| Each PAC's root governance rules | Writes, archiving, and access inside that PAC's own folder |
| The working PAC | Project rules and project memory |
| The persona PAC | Persona voice and private agent memory |

The **working PAC** is the mounted PAC that holds the project in focus. The **persona PAC** is the mounted PAC that holds the persona line in use. Member standards define the concrete governance files. For PASW, that file is root `AGENTS.md` ([`pasw/SPEC.md`](pasw/SPEC.md)).

### Sovereignty and privacy

Only explicitly mounted PACs are in scope for a session. A session **MAY** mount a PAC owned by another person or team. Sovereignty remains strict against unmounted PACs. Private-scoped project data stays inside its project; it **MUST NOT** leak into shared persona memory. Member standards define the concrete schema fields. For PASW, that field is `sensitivity: private` ([`pasw/SPEC.md`](pasw/SPEC.md)).

Multi-PAC composition is a conceptual target under iteration. The active wire schema remains `pacVersion: "0.1"` (single-root validation) pending a future `pacVersion: "0.2"` refactor.

## Transport and archive packaging

A PABS pack (`{packId}.pabs/`) or a PASW workspace tree **MAY** travel without an archive. The archive is optional packaging when instances travel together, or when a single instance should be hashed or transported as one file.

| Extension | Meaning |
| --- | --- |
| `.pac.zip` | Zip archive of a PAC bundle |
| `.pac.gz` | Gzip (typically tar-then-gzip) archive of a PAC bundle |
| `.pacx` | Single-extension alternative for the same bundle |

Archive files **MUST** use one of those extensions. A bare `.pac` file extension is widely used for Proxy Auto-Config; it **MUST NOT** identify a PAC archive. A live storage-root display name **MAY** end in `.pac` (a folder); that form is defined in [`pasw/SPEC.md`](pasw/SPEC.md).

The archive root index is `pac.manifest.yaml` (`kind: archive`, `pacVersion: "0.1"`). Field schema: [`pasw/schemas/pac.manifest.schema.json`](pasw/schemas/pac.manifest.schema.json). A PASW workspace uses the same filename with `kind: pasw-workspace` (see [`pasw/SPEC.md`](pasw/SPEC.md)).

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

Packed PASW folders inside an archive use the `.pasw` suffix. Unpacked example: [`examples/example-archive/`](examples/example-archive/). Copy-ready workspace manifest: [`pasw/templates/pac.manifest.yaml`](pasw/templates/pac.manifest.yaml).

| Entry | Required | Notes |
| --- | --- | --- |
| `pac.manifest.yaml` | Yes, when using the archive form | Index; `kind: archive` |
| `{packId}.pabs/` | Optional | PABS pack instances ([`pabs/standard/pabs-authoring.md`](pabs/standard/pabs-authoring.md)) |
| `{id}.pasw/` or a PASW storage-root tree | Optional | PASW instance ([`pasw/SPEC.md`](pasw/SPEC.md)) |
| `README.md` | Optional | Human index |

An archive **MAY** contain only PABS instances, only a PASW instance, or both.
