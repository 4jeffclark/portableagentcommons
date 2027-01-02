"""Ordered portfolio-composition pipeline runner.

Executes mapping and weights skills in a single workspace so agents cannot skip
confirmation handoffs:

1. holdings-standards-map
2. holdings-map-confirmation (auto-confirm, or require an existing confirmed map)
3. theme-map-inference
4. theme-map-confirmation (auto-confirm, or require an existing confirmed map)
5. period-weight-reconstruction (required input for the weights table)
6. portfolio-weights-table

CLI::

    python -m pc_lib.composition_runner --datastore DIR --workspace DIR \\
        --period-start YYYYMMDD --period-end YYYYMMDD --auto-confirm true
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from pc_lib.cli import SkillArgs, SkillResult
from pc_lib.persona_meta import persona_metadata
from pc_lib.validation import collect_datastore_integrity_errors
from pc_lib.skills import (
    holdings_map_confirmation,
    holdings_standards_map,
    period_weight_reconstruction,
    portfolio_weights_table,
    theme_map_confirmation,
    theme_map_inference,
)

COMPOSITION_STEP_IDS = (
    "holdings-standards-map",
    "holdings-map-confirmation",
    "theme-map-inference",
    "theme-map-confirmation",
    "period-weight-reconstruction",
    "portfolio-weights-table",
)

_STEP_FNS: dict[str, Callable[[SkillArgs], SkillResult]] = {
    "holdings-standards-map": holdings_standards_map.run,
    "holdings-map-confirmation": holdings_map_confirmation.run,
    "theme-map-inference": theme_map_inference.run,
    "theme-map-confirmation": theme_map_confirmation.run,
    "period-weight-reconstruction": period_weight_reconstruction.run,
    "portfolio-weights-table": portfolio_weights_table.run,
}

_CONFIRMATION_ARTIFACTS = {
    "holdings-map-confirmation": ("holdings-map-confirmation", "HoldingsMap.csv"),
    "theme-map-confirmation": ("theme-map-confirmation", "ThemeMap.csv"),
}


@dataclass
class PipelineResult:
    status: str
    steps: list[dict[str, Any]] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "skill": "composition-runner",
            "status": self.status,
            "steps": self.steps,
            "artifacts": self.artifacts,
            "messages": self.messages,
            "metrics": self.metrics,
        }


def _confirmed_map_present(workspace: Path, step_id: str) -> bool:
    spec = _CONFIRMATION_ARTIFACTS.get(step_id)
    if not spec:
        return False
    folder, name = spec
    path = workspace / folder / name
    if not path.is_file():
        return False
    from pc_lib.canonical import read_csv

    return bool(read_csv(path))


def run_composition_pipeline(args: SkillArgs, auto_confirm: bool = True) -> PipelineResult:
    """Run the ordered composition sequence in ``args.workspace``."""
    args.workspace.mkdir(parents=True, exist_ok=True)
    args.auto_confirm = auto_confirm
    pipeline = PipelineResult(status="ok", metrics=persona_metadata())
    pipeline.metrics["autoConfirm"] = auto_confirm
    pipeline.metrics["steps"] = ",".join(COMPOSITION_STEP_IDS)
    pipeline.metrics["validationPass"] = True

    integrity = collect_datastore_integrity_errors(args.datastore)
    if integrity:
        pipeline.status = "error"
        pipeline.messages.extend(integrity)
        pipeline.metrics["validationPass"] = False
        pipeline.metrics["integrityErrors"] = "; ".join(integrity)
        pipeline.messages.append(
            "Fail-closed: datastore integrity check failed (canonical shards or raw hashes)."
        )
        return pipeline

    for step_id in COMPOSITION_STEP_IDS:
        if (
            not auto_confirm
            and step_id in _CONFIRMATION_ARTIFACTS
            and _confirmed_map_present(args.workspace, step_id)
        ):
            pipeline.messages.append(
                f"Using existing confirmed map for {step_id}; skipped re-copy."
            )
            pipeline.steps.append(
                {"skill": step_id, "status": "skipped_existing_confirmed", "messages": []}
            )
            continue
        if not auto_confirm and step_id in _CONFIRMATION_ARTIFACTS:
            folder, name = _CONFIRMATION_ARTIFACTS[step_id]
            msg = (
                f"Fail-closed: {folder}/{name} is not confirmed. "
                "Pass --auto-confirm or confirm the map before continuing."
            )
            pipeline.status = "error"
            pipeline.messages.append(msg)
            pipeline.steps.append({"skill": step_id, "status": "error", "messages": [msg]})
            return pipeline

        result = _STEP_FNS[step_id](args)
        pipeline.steps.append(
            {
                "skill": step_id,
                "status": result.status,
                "messages": list(result.messages),
                "metrics": result.metrics,
            }
        )
        pipeline.artifacts.extend(result.artifacts)
        pipeline.messages.extend(result.messages)
        if result.status != "ok":
            pipeline.status = "error"
            pipeline.messages.append(f"Ordered composition pipeline stopped at {step_id}.")
            return pipeline

    weights_ok = False
    theme_ok = False
    for step in pipeline.steps:
        if step["skill"] == "theme-map-inference" and step["status"] == "ok":
            theme_ok = int((step.get("metrics") or {}).get("assignmentCount") or 0) > 0
        if step["skill"] == "portfolio-weights-table" and step["status"] == "ok":
            weights_ok = int((step.get("metrics") or {}).get("rowCount") or 0) > 0
    pipeline.metrics["themeMapNonEmpty"] = theme_ok
    pipeline.metrics["weightsTableNonEmpty"] = weights_ok
    pipeline.metrics["validationPass"] = pipeline.status == "ok" and theme_ok and weights_ok
    return pipeline


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description=(
            "Ordered composition pipeline: holdings-standards-map -> "
            "holdings-map-confirmation -> theme-map-inference -> "
            "theme-map-confirmation -> period-weight-reconstruction -> "
            "portfolio-weights-table"
        )
    )
    p.add_argument("--datastore", required=True, type=Path)
    p.add_argument("--workspace", required=True, type=Path)
    p.add_argument("--period-start", help="analysis period start YYYYMMDD")
    p.add_argument("--period-end", help="analysis period end YYYYMMDD")
    p.add_argument(
        "--rollup-lens",
        choices=("standards", "theme", "thesis"),
        default="theme",
    )
    p.add_argument(
        "--auto-confirm",
        choices=("true", "false"),
        default="true",
        help="auto-confirm mapping handoffs (default true for the ordered runner)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    ns = build_parser().parse_args(argv)
    args = SkillArgs(
        datastore=ns.datastore.expanduser().resolve(),
        workspace=ns.workspace.expanduser().resolve(),
        period_start=ns.period_start,
        period_end=ns.period_end,
        rollup_lens=ns.rollup_lens,
        auto_confirm=ns.auto_confirm == "true",
    )
    result = run_composition_pipeline(args, auto_confirm=args.auto_confirm)
    out = args.workspace / "composition-pipeline-result.json"
    payload = result.to_dict()
    payload["completedAt"] = datetime.now(timezone.utc).isoformat()
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    for msg in result.messages:
        print(msg, file=sys.stderr)
    validation_pass = bool(result.metrics.get("validationPass"))
    if result.status != "ok" or not validation_pass:
        print(f"composition-runner: {result.status}", file=sys.stderr)
        if not validation_pass:
            print("composition-runner: validationPass=False", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
