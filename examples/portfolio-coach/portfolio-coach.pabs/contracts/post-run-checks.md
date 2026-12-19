# PortfolioCoach post-run checks

Pack-specific extensions of the generic PABS [`post-run-checklist.md`](../../../../pabs/standard/post-run-checklist.md). The generic checklist is domain-agnostic; these two checks apply only to this pack.

Use the same ids in attestation (`S5`, `D3`) so existing reports stay comparable.

## S5 — exposure quality flag

When `market-environment` (or another skill in this pack) returns `status: warn` **or** `exposureQualityValid: false` in `skill-result.json` / `Metrics.csv`, attestation **MUST** reflect failure or document the gap — not a silent pass.

This specializes generic checklist S5 (contract-defined quality flags).

## D3 — portfolio linkage exposure symbols

Portfolio linkage exposure symbols **MUST** pass a sanity check:

- No numeric-only tickers in weight tables
- When `exposureQualityValid: false`, omit exposure tables and attest **failed** with item `D3`

Details and the fail-closed banner: [`market-regime-review-report-artifact-contract.md`](market-regime-review-report-artifact-contract.md). Test fixture notes: [`../documentation/testing/d3-exposure-quality-gate.md`](../documentation/testing/d3-exposure-quality-gate.md).
