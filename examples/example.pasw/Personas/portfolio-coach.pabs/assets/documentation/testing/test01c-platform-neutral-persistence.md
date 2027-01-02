# test01c — platform-neutral persistence (synthetic)

Exercise the persona-level persistence contract after the Grok Web / inline-connector workaround was removed from this PABS persona.

## Expected flags

| Stage | `localValidationPass` | `persistenceVerified` | `validationPass` | ingest process exit |
| --- | --- | --- | --- | --- |
| Local ingest complete, remote not yet verified | `true` | `false` | `false` | `0` |
| Fresh remote read-back + `verify-persistence` pass | `true` | `true` | `true` | n/a |

An unverified remote run must never emit overall `validationPass=true`.

## TransferPlan.json

Every planned file has `destRelativePath`, `destFolderRelativePath`, `destFileName`, `bytes`, `sha256`, `action`, and `sourceRelativePath` when copying from `inputs/`. There is no `needsUserAssistedUpload` field and no `inlineThresholdBytes` / 5 KB heuristic.

Persist planned files with the host platform storage integration. Host-specific upload UX belongs in the host platform layer, not this persona.

## Automated coverage

`assets/pc-lib/tests/test_01c_platform_neutral_persistence.py` (synthetic View Summary only; no real E*TRADE data).
