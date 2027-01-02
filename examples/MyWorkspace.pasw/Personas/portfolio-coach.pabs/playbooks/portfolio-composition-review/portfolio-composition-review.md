# Playbook — portfolio-composition-review

## Ordered composition pipeline

Agents **must** run mapping and weights through the ordered runner (or the same
step sequence in one `{agentWorkspace}`). Skipping confirmation handoffs is a
fail-closed error.

### Step sequence

| Order | Skill | Handoff artifact | Gate |
| --- | --- | --- | --- |
| 1 | `holdings-standards-map` | `holdings-standards-map/HoldingsMap.csv` | inferred map |
| 2 | `holdings-map-confirmation` | `holdings-map-confirmation/HoldingsMap.csv` | `holdings-map-confirmed` |
| 3 | `theme-map-inference` | `theme-map-inference/ThemeMap.csv` | fails closed if confirmed HoldingsMap is missing/empty or held symbols are unmapped |
| 4 | `theme-map-confirmation` | `theme-map-confirmation/ThemeMap.csv` | `theme-map-confirmed` |
| 5 | `period-weight-reconstruction` | `period-weight-reconstruction/SymbolWeights.csv` | required input for weights |
| 6 | `portfolio-weights-table` | `portfolio-weights-table/ThemeExposure.csv` (theme lens) | fails closed if confirmed ThemeMap is missing/empty or held symbols are unmapped |

Thesis lens inserts `thesis-registry-inference` → `thesis-registry-confirmation`
after step 4. Standards lens still requires steps 1–2 and 5–6 (theme steps 3–4
are skipped only when `rollupLens` is `standards`).

### Runner invocation

From the persona root (`portfolio-coach.pabs/`), with `assets/pc-lib` on `PYTHONPATH`:

```bash
python -m pc_lib.composition_runner \
  --datastore "$USER_DATASTORE" \
  --workspace "$AGENT_WORKSPACE" \
  --period-start "$PERIOD_START" \
  --period-end "$PERIOD_END" \
  --rollup-lens theme \
  --auto-confirm true
```

```powershell
python -m pc_lib.composition_runner --datastore $env:USER_DATASTORE --workspace $env:AGENT_WORKSPACE --period-start $PERIOD_START --period-end $PERIOD_END --auto-confirm true
```

- `--auto-confirm true` (runner default) copies inferred maps into the
  confirmation folders so the pipeline cannot skip those handoffs.
- `--auto-confirm false` requires an already-confirmed `HoldingsMap.csv` /
  `ThemeMap.csv` in the workspace confirmation folders; otherwise the runner
  fails closed.

Writes `composition-pipeline-result.json` under `{agentWorkspace}`.

### Persistence

Read canonical tables from the persisted remote `{userDatastore}` copy. Do not
treat a workspace file or a self-attested `datastore-merge-complete` gate as
proof of persistence. Destination verification requires a fresh read-back from
`{userDatastore}` with exact SHA-256 and byte-size equality versus the local
source. Overall pass requires `localValidationPass` **and** `persistenceVerified`.
