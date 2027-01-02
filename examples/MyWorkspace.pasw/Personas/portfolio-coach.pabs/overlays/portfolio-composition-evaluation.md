# Overlay — portfolio-composition-evaluation

## Overlay Kind

`evaluation`

## Location

`overlays/`

## Purpose

Structured portfolio evaluation: entry interview, scorecard, judgment, exit interview.

## Procedure

When `evaluation == true` on `portfolio-composition-review`:

1. Run `evaluation-entry-interview` after mapping gates and core quantification
2. Agent synthesizes portfolio evaluation scorecard and judgment sections
3. Run `exit-interview`
4. Merge into the delivered report file Evaluation section

## Used skills

- `skills/evaluation-entry-interview`
- `skills/exit-interview`
