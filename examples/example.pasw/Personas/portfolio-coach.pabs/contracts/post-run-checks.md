# PortfolioCoach post-run checks

After a run, attest these persona-specific checks together with each output contract. The checks apply only to this persona.

Use the same ids in attestation (`S5`, `D3`) so existing reports stay comparable.

## S5 — exposure quality flag

When `market-environment` (or another skill in this persona) returns `status: warn` **or** `exposureQualityValid: false` in `skill-result.json` / `Metrics.csv`, attestation **MUST** reflect failure or document the gap — not a silent pass.

This specializes generic checklist S5 (contract-defined quality flags).

## D3 — portfolio linkage exposure symbols

Portfolio linkage exposure symbols **MUST** pass a sanity check:

- No numeric-only tickers in weight tables
- When `exposureQualityValid: false`, omit exposure tables and attest **failed** with item `D3`

Details and the fail-closed banner: [`market-regime-review-report-artifact-contract.md`](market-regime-review-report-artifact-contract.md). Test fixture notes: [`../assets/documentation/testing/d3-exposure-quality-gate.md`](../assets/documentation/testing/d3-exposure-quality-gate.md).
