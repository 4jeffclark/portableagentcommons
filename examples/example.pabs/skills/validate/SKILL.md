---
name: validate
description: Check a local PAC, PASW, PABS, or project folder against the aligned model.
compatibility: Requires Python 3.11+
---

# Validate

Checks a local folder. The rules are in `contracts/validation-contract.md`.

## Procedure

1. Run the script on the folder to check.
2. Read errors and warnings.
3. Report errors as failures. Report width warnings separately.

```bash
python scripts/run.py PATH
```

The script is `scripts/run.py`. It uses `assets/pac-lib`.
