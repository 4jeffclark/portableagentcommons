"""Common CLI for PortfolioCoach skill scripts."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable


@dataclass
class SkillArgs:
    datastore: Path
    workspace: Path
    period_start: str | None = None
    period_end: str | None = None
    symbol: str | None = None
    thematic: bool | None = None
    rollup_lens: str | None = None
    review_focus: str | None = None
    event_type: str | None = None
    market_depth: str | None = None
    input_dir: Path | None = None
    evaluation: bool = False
    auto_confirm: bool = False
    max_file_bytes: int = 0
    remote_verified: bool = False
    transfer_plan: Path | None = None
    remote_snapshot: Path | None = None


@dataclass
class SkillResult:
    skill: str
    status: str
    artifacts: list[str] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_parser(skill_id: str) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=f"PortfolioCoach skill: {skill_id}")
    p.add_argument("--datastore", required=True, type=Path, help="userDatastore root")
    p.add_argument("--workspace", required=True, type=Path, help="agentWorkspace output root")
    p.add_argument("--period-start", help="analysis period start YYYYMMDD")
    p.add_argument("--period-end", help="analysis period end YYYYMMDD")
    p.add_argument("--symbol", help="target symbol for unit-level skills")
    p.add_argument(
        "--thematic",
        choices=("true", "false"),
        help="thematic rollup lens for aggregate skills",
    )
    p.add_argument(
        "--rollup-lens",
        choices=("standards", "theme", "thesis"),
        help="aggregate rollup lens",
    )
    p.add_argument(
        "--review-focus",
        choices=("lifecycle", "stale", "event"),
        help="symbol-trade review focus",
    )
    p.add_argument("--event-type", help="event qualifier for event focus (e.g. IPO)")
    p.add_argument(
        "--market-depth",
        choices=("summary", "full"),
        help="market-environment depth",
    )
    p.add_argument("--input-dir", type=Path, help="directory with upstream skill CSV outputs")
    p.add_argument(
        "--evaluation",
        choices=("true", "false"),
        default="false",
        help="evaluation overlay active",
    )
    p.add_argument(
        "--auto-confirm",
        choices=("true", "false"),
        default="false",
        help="auto-confirm mapping handoffs (composition runner)",
    )
    p.add_argument(
        "--max-file-bytes",
        type=int,
        default=0,
        help=(
            "shard canonical CSVs larger than this many bytes "
            "(0 disables; default 0 writes a single human-readable CSV)"
        ),
    )
    p.add_argument(
        "--remote-verified",
        choices=("true", "false"),
        default="false",
        help="caller already ran verify-persistence against a remote snapshot",
    )
    p.add_argument(
        "--transfer-plan",
        type=Path,
        help="TransferPlan.json for remote persistence verification",
    )
    p.add_argument(
        "--remote-snapshot",
        type=Path,
        help="freshly downloaded remote {userDatastore} snapshot directory",
    )
    return p


def parse_args(skill_id: str, argv: list[str] | None = None) -> SkillArgs:
    ns = build_parser(skill_id).parse_args(argv)
    thematic = None if ns.thematic is None else ns.thematic == "true"
    return SkillArgs(
        datastore=ns.datastore.expanduser().resolve(),
        workspace=ns.workspace.expanduser().resolve(),
        period_start=ns.period_start,
        period_end=ns.period_end,
        symbol=ns.symbol,
        thematic=thematic,
        rollup_lens=ns.rollup_lens,
        review_focus=ns.review_focus,
        event_type=ns.event_type,
        market_depth=ns.market_depth,
        input_dir=ns.input_dir.expanduser().resolve() if ns.input_dir else None,
        evaluation=ns.evaluation == "true",
        auto_confirm=ns.auto_confirm == "true",
        max_file_bytes=int(ns.max_file_bytes),
        remote_verified=ns.remote_verified == "true",
        transfer_plan=ns.transfer_plan.expanduser().resolve() if ns.transfer_plan else None,
        remote_snapshot=ns.remote_snapshot.expanduser().resolve() if ns.remote_snapshot else None,
    )


def write_result(workspace: Path, skill_id: str, result: SkillResult) -> Path:
    from pc_lib.persona_meta import persona_metadata

    workspace.mkdir(parents=True, exist_ok=True)
    result.skill = skill_id
    result.metrics = {**persona_metadata(), **(result.metrics or {})}
    out = workspace / "skill-result.json"
    payload = result.to_dict()
    payload["completedAt"] = datetime.now(timezone.utc).isoformat()
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out


def run_main(skill_id: str, run_fn: Callable[[SkillArgs], SkillResult], argv: list[str] | None = None) -> int:
    try:
        args = parse_args(skill_id, argv)
        args.workspace.mkdir(parents=True, exist_ok=True)
        result = run_fn(args)
        write_result(args.workspace, skill_id, result)
        for msg in result.messages:
            print(msg, file=sys.stderr)
        if result.status != "ok":
            print(f"skill {skill_id}: {result.status}", file=sys.stderr)
            return 1
        return 0
    except Exception as exc:  # noqa: BLE001 — skill scripts report failure to agent
        fail = SkillResult(skill=skill_id, status="error", messages=[str(exc)])
        try:
            args = parse_args(skill_id, argv)
            write_result(args.workspace, skill_id, fail)
        except Exception:
            pass
        print(str(exc), file=sys.stderr)
        return 1


def build_verify_persistence_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="verify-persistence",
        description=(
            "Compare TransferPlan.json against a freshly downloaded remote "
            "{userDatastore} snapshot. Never self-attest persistence from a local copy."
        ),
    )
    p.add_argument("--plan", required=True, type=Path, help="path to TransferPlan.json")
    p.add_argument(
        "--remote-snapshot",
        required=True,
        type=Path,
        help="directory containing a freshly downloaded remote userDatastore snapshot",
    )
    p.add_argument(
        "--output",
        type=Path,
        help="PersistenceVerification.csv output path (default: <snapshot>/PersistenceVerification.csv)",
    )
    return p


def verify_persistence_main(argv: list[str] | None = None) -> int:
    from pc_lib.transfer_plan import (
        load_transfer_plan,
        verify_transfer_plan,
        write_persistence_verification,
    )

    ns = build_verify_persistence_parser().parse_args(argv)
    plan_path = ns.plan.expanduser().resolve()
    snapshot = ns.remote_snapshot.expanduser().resolve()
    output = (
        ns.output.expanduser().resolve()
        if ns.output
        else snapshot / "PersistenceVerification.csv"
    )
    try:
        plan = load_transfer_plan(plan_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"verify-persistence: cannot read plan: {exc}", file=sys.stderr)
        return 1
    ok, rows, errors = verify_transfer_plan(plan, snapshot)
    write_persistence_verification(output, rows)
    for err in errors:
        print(err, file=sys.stderr)
    if not ok:
        print("verify-persistence: persistenceVerified=False", file=sys.stderr)
        return 1
    print("verify-persistence: persistenceVerified=True")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "verify-persistence":
        return verify_persistence_main(args[1:])
    print(
        "usage: python -m pc_lib.cli verify-persistence --plan TransferPlan.json "
        "--remote-snapshot DIR [--output PersistenceVerification.csv]",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
