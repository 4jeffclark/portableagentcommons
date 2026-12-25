# Example PAC archive (unpacked)

Unpacked PAC archive (optional transport). A live archive file would be `.pac.zip`, `.pac.gz`, or `.pacx`. Do not use a bare `.pac` file extension.

| Entry | Role |
| --- | --- |
| `pac.manifest.yaml` | Archive index (`kind: archive`) |
| `hello-world.pabs/` | PABS pack instance |
| `example-workspace.pasw/` | Packed PASW workspace instance |

The packed workspace folder uses the `.pasw` suffix. The same workspace, when live, uses storage-root display name `example-workspace.pac`. Those are different forms of one workspace. Workspace display name is `pac.manifest.yaml` `name`.

PAC specification: [`../../SPEC.md`](../../SPEC.md). PAC archive: [`../../SPEC.md#artifact-pac-archive-paczip--pacgz--pacx`](../../SPEC.md#artifact-pac-archive-paczip--pacgz--pacx).
