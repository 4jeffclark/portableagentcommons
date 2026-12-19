#!/usr/bin/env python3
"""Deterministic roster.csv participant_id grammar (pasw/SPEC.md section 3.1.3)."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROSTER_REQUIRED_COLUMNS = [
    "participant_id",
    "participant_name",
    "type",
    "platform",
    "share_identity",
    "owner",
    "role",
]

ROSTER_REQUIRED_NONEMPTY = [
    "participant_id",
    "participant_name",
    "type",
    "platform",
    "share_identity",
    "role",
]

SEGMENT_RE = re.compile(r"^[a-z0-9-]+$")
HUMAN_TYPE = "Human"

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"
ROSTER_SCHEMA = SCHEMAS_DIR / "roster.schema.json"


def split_segments(value: str) -> list[str]:
    return value.split(".")


def is_segment(value: str) -> bool:
    return bool(SEGMENT_RE.fullmatch(value))


def load_roster_schema() -> dict:
    return json.loads(ROSTER_SCHEMA.read_text(encoding="utf-8"))


def rows_as_json(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    payload: list[dict[str, str]] = []
    for row in rows:
        payload.append({col: (row.get(col) or "") for col in ROSTER_REQUIRED_COLUMNS})
    return payload


def validate_roster_schema(rows: list[dict[str, str]], label: str) -> list[str]:
    errors: list[str] = []
    if not ROSTER_SCHEMA.is_file():
        return [f"{ROSTER_SCHEMA}: missing roster.schema.json"]
    try:
        from jsonschema import Draft202012Validator  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "Missing dependencies. Install with: pip install -r pabs/standard/requirements.txt"
        ) from exc
    schema = load_roster_schema()
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    for error in sorted(validator.iter_errors(rows_as_json(rows)), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in error.path) or "(root)"
        errors.append(f"{label}: schema {loc}: {error.message}")
    return errors


def validate_participant_id_row(
    *,
    line: int,
    pid: str,
    typ: str,
    platform: str,
    owner: str,
    label: str,
) -> list[str]:
    errors: list[str] = []
    if not pid:
        return errors
    segments = split_segments(pid)
    for i, seg in enumerate(segments, start=1):
        if not is_segment(seg):
            errors.append(
                f"{label}: line {line}: participant_id segment {i} {seg!r} "
                "must match ^[a-z0-9-]+$ (lowercase ASCII letters, digits, hyphens)"
            )
            return errors
    if not is_segment(platform):
        errors.append(
            f"{label}: line {line}: platform {platform!r} must match ^[a-z0-9-]+$"
        )
    if typ == HUMAN_TYPE:
        if len(segments) != 1:
            errors.append(
                f"{label}: line {line}: Human participant_id {pid!r} must be "
                "exactly one segment (<human>)"
            )
        return errors
    if len(segments) not in (2, 3):
        errors.append(
            f"{label}: line {line}: Agent participant_id {pid!r} must be "
            "<owner>.<platform> or <owner>.<platform>.<instance>"
        )
        return errors
    if not owner:
        return errors
    if segments[0] != owner:
        errors.append(
            f"{label}: line {line}: participant_id segment 1 {segments[0]!r} "
            f"must equal owner {owner!r}"
        )
    if segments[1] != platform:
        errors.append(
            f"{label}: line {line}: participant_id segment 2 {segments[1]!r} "
            f"must equal platform {platform!r}"
        )
    return errors


def validate_agent_multiplicity(
    rows: list[dict[str, str]],
    label: str,
) -> list[str]:
    errors: list[str] = []
    groups: dict[tuple[str, str], list[tuple[int, str, list[str]]]] = defaultdict(list)
    for i, row in enumerate(rows, start=2):
        typ = (row.get("type") or "").strip()
        if typ == HUMAN_TYPE:
            continue
        pid = (row.get("participant_id") or "").strip()
        owner = (row.get("owner") or "").strip()
        platform = (row.get("platform") or "").strip()
        if not pid or not owner or not platform:
            continue
        segments = split_segments(pid)
        if any(not is_segment(seg) for seg in segments):
            continue
        if len(segments) not in (2, 3):
            continue
        groups[(owner, platform)].append((i, pid, segments))

    for (owner, platform), members in groups.items():
        if len(members) == 1:
            line, pid, segments = members[0]
            if len(segments) != 2:
                errors.append(
                    f"{label}: line {line}: participant_id {pid!r} must be "
                    f"{owner}.{platform} because this owner has a single "
                    f"participant on platform {platform!r}"
                )
            continue
        instances: dict[str, int] = {}
        for line, pid, segments in members:
            if len(segments) != 3:
                errors.append(
                    f"{label}: line {line}: participant_id {pid!r} must be "
                    f"{owner}.{platform}.<instance> because this owner has "
                    f"{len(members)} participants on platform {platform!r}"
                )
                continue
            instance = segments[2]
            if instance in instances:
                errors.append(
                    f"{label}: line {line}: duplicate instance {instance!r} "
                    f"for owner {owner!r} platform {platform!r} "
                    f"(also line {instances[instance]})"
                )
            else:
                instances[instance] = line
    return errors


def validate_roster_rows(
    rows: list[dict[str, str]],
    *,
    label: str,
    min_rows: int = 1,
    headers: list[str] | None = None,
) -> list[str]:
    errors: list[str] = []
    if headers is not None and headers != ROSTER_REQUIRED_COLUMNS:
        errors.append(
            f"{label}: header must be exactly {ROSTER_REQUIRED_COLUMNS}, got {headers}"
        )
    if len(rows) < min_rows:
        errors.append(f"{label}: need at least {min_rows} data row(s)")

    ids: list[str] = []
    for i, row in enumerate(rows, start=2):
        for col in ROSTER_REQUIRED_NONEMPTY:
            if not (row.get(col) or "").strip():
                errors.append(f"{label}: line {i}: {col} is empty")
        pid = (row.get("participant_id") or "").strip()
        typ = (row.get("type") or "").strip()
        platform = (row.get("platform") or "").strip()
        owner = (row.get("owner") or "").strip()
        if pid:
            ids.append(pid)
        errors.extend(
            validate_participant_id_row(
                line=i,
                pid=pid,
                typ=typ,
                platform=platform,
                owner=owner,
                label=label,
            )
        )

    seen: set[str] = set()
    for pid in ids:
        if pid in seen:
            errors.append(f"{label}: duplicate participant_id {pid!r}")
        seen.add(pid)
    id_set = set(ids)

    human_owners: list[str] = []
    for i, row in enumerate(rows, start=2):
        typ = (row.get("type") or "").strip()
        pid = (row.get("participant_id") or "").strip()
        owner = (row.get("owner") or "").strip()
        if typ == HUMAN_TYPE and (not owner or owner == pid):
            human_owners.append(pid)
        if not owner:
            if typ != HUMAN_TYPE:
                errors.append(
                    f"{label}: line {i}: empty owner is only allowed on a Human PAC owner row"
                )
        elif owner not in id_set:
            errors.append(
                f"{label}: line {i}: owner {owner!r} is not a participant_id in this roster"
            )
        elif owner and not is_segment(owner) and typ != HUMAN_TYPE:
            errors.append(
                f"{label}: line {i}: owner {owner!r} must be a one-segment participant_id"
            )

    if not human_owners:
        errors.append(
            f"{label}: need at least one Human owner row "
            "(type Human with empty owner, or owner equal to participant_id)"
        )

    errors.extend(validate_agent_multiplicity(rows, label))
    errors.extend(validate_roster_schema(rows, label))
    return errors


def validate_roster_file(path: Path, *, min_rows: int = 1) -> list[str]:
    if not path.is_file():
        return [f"{path}: missing roster.csv"]
    with path.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            return [f"{path}: missing header row"]
        headers = list(reader.fieldnames)
        rows = list(reader)
    return validate_roster_rows(
        rows, label=str(path), min_rows=min_rows, headers=headers
    )
