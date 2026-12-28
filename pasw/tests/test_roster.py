#!/usr/bin/env python3
"""Unit tests for the deterministic roster.csv participant_id grammar."""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from roster import (  # noqa: E402
    SEGMENT_RE,
    validate_roster_file,
    validate_roster_rows,
)

HEADER = [
    "participant_id",
    "participant_name",
    "type",
    "platform",
    "share_identity",
    "owner",
    "role",
]


def _row(
    pid: str,
    name: str,
    typ: str,
    platform: str,
    share: str,
    owner: str,
    role: str,
) -> dict[str, str]:
    return {
        "participant_id": pid,
        "participant_name": name,
        "type": typ,
        "platform": platform,
        "share_identity": share,
        "owner": owner,
        "role": role,
    }


HUMAN = _row(
    "owner-example",
    "Owner",
    "Human",
    "human",
    "owner@example.com",
    "",
    "PASW Owner",
)
GROKBUILD = _row(
    "owner-example.grokbuild",
    "Grok Build",
    "Agent",
    "grokbuild",
    "owner@example.com",
    "owner-example",
    "Desktop agent",
)
GROKWEB = _row(
    "owner-example.grokweb",
    "Grok Web",
    "Agent",
    "grokweb",
    "assistant@example.com",
    "owner-example",
    "Project chat",
)
GEMINIWEB = _row(
    "owner-example.geminiweb",
    "Gemini Web",
    "Agent",
    "geminiweb",
    "owner@example.com",
    "owner-example",
    "Project chat",
)
GEMINICONSUMERAGENT = _row(
    "owner-example.geminiconsumeragent",
    "Gemini Consumer Agent",
    "Agent",
    "geminiconsumeragent",
    "owner@example.com",
    "owner-example",
    "Consumer agent tab",
)


def _errors(rows: list[dict[str, str]], *, min_rows: int = 1) -> list[str]:
    return validate_roster_rows(rows, label="roster.csv", min_rows=min_rows, headers=HEADER)


class SegmentGrammarTests(unittest.TestCase):
    def test_segment_re_accepts_hyphenated_lowercase(self) -> None:
        self.assertTrue(SEGMENT_RE.fullmatch("owner-example"))
        self.assertTrue(SEGMENT_RE.fullmatch("jane-doe"))
        self.assertTrue(SEGMENT_RE.fullmatch("morgan-001"))
        self.assertTrue(SEGMENT_RE.fullmatch("grokbuild"))

    def test_segment_re_rejects_dot_upper_underscore(self) -> None:
        self.assertIsNone(SEGMENT_RE.fullmatch("owner.example"))
        self.assertIsNone(SEGMENT_RE.fullmatch("Owner"))
        self.assertIsNone(SEGMENT_RE.fullmatch("owner_example"))
        self.assertIsNone(SEGMENT_RE.fullmatch(""))


class ValidRosterTests(unittest.TestCase):
    def test_kit_shape_human_plus_single_agents(self) -> None:
        example_bot = _row(
            "owner-example.example-bot",
            "Example Assistant",
            "Agent-Team",
            "example-bot",
            "assistant@example.com",
            "owner-example",
            "Lead",
        )
        errors = _errors([HUMAN, example_bot, GROKBUILD], min_rows=2)
        self.assertEqual(errors, [])

    def test_invited_human_and_multi_instance_agents(self) -> None:
        jane = _row(
            "jane-doe",
            "Jane Doe",
            "Human",
            "human",
            "jane@example.com",
            "owner-example",
            "Collaborator",
        )
        bot_a = _row(
            "owner-example.grokbot.assistant",
            "Assistant",
            "Agent-Team",
            "grokbot",
            "assistant@example.com",
            "owner-example",
            "Lead",
        )
        bot_b = _row(
            "owner-example.grokbot.researcher",
            "Researcher",
            "Agent-Team",
            "grokbot",
            "researcher@example.com",
            "owner-example",
            "Research",
        )
        tf1 = _row(
            "owner-example.teamfoundry.morgan-001",
            "Morgan 001",
            "Agent",
            "teamfoundry",
            "morgan-001@example.com",
            "owner-example",
            "Line Morgan instance 001",
        )
        tf2 = _row(
            "owner-example.teamfoundry.morgan-002",
            "Morgan 002",
            "Agent",
            "teamfoundry",
            "morgan-002@example.com",
            "owner-example",
            "Line Morgan instance 002",
        )
        errors = _errors(
            [
                HUMAN,
                jane,
                GROKBUILD,
                GROKWEB,
                GEMINIWEB,
                GEMINICONSUMERAGENT,
                bot_a,
                bot_b,
                tf1,
                tf2,
            ]
        )
        self.assertEqual(errors, [])

    def test_mixed_two_and_three_segment_ids_on_same_platform(self) -> None:
        first = _row(
            "owner-example.grokbot",
            "Assistant",
            "Agent-Team",
            "grokbot",
            "assistant@example.com",
            "owner-example",
            "Lead",
        )
        second = _row(
            "owner-example.grokbot.researcher",
            "Researcher",
            "Agent-Team",
            "grokbot",
            "researcher@example.com",
            "owner-example",
            "Research",
        )
        errors = _errors([HUMAN, first, second])
        self.assertEqual(errors, [])

    def test_three_segment_singleton_is_valid(self) -> None:
        named = _row(
            "owner-example.grokbuild.desktop",
            "Grok Build",
            "Agent",
            "grokbuild",
            "owner@example.com",
            "owner-example",
            "Desktop agent",
        )
        errors = _errors([HUMAN, named])
        self.assertEqual(errors, [])

    def test_geminiweb_shares_pac_owner_share_identity(self) -> None:
        self.assertEqual(GEMINIWEB["share_identity"], HUMAN["share_identity"])
        self.assertEqual(GEMINIWEB["share_identity"], "owner@example.com")
        self.assertEqual(GEMINIWEB["participant_id"], "owner-example.geminiweb")
        self.assertEqual(GEMINIWEB["platform"], "geminiweb")
        self.assertEqual(GEMINIWEB["type"], "Agent")
        errors = _errors([HUMAN, GEMINIWEB])
        self.assertEqual(errors, [])

    def test_geminiconsumeragent_shares_pac_owner_share_identity(self) -> None:
        self.assertEqual(
            GEMINICONSUMERAGENT["share_identity"], HUMAN["share_identity"]
        )
        self.assertEqual(GEMINICONSUMERAGENT["share_identity"], "owner@example.com")
        self.assertEqual(
            GEMINICONSUMERAGENT["participant_id"],
            "owner-example.geminiconsumeragent",
        )
        self.assertEqual(GEMINICONSUMERAGENT["platform"], "geminiconsumeragent")
        self.assertEqual(GEMINICONSUMERAGENT["type"], "Agent")
        errors = _errors([HUMAN, GEMINICONSUMERAGENT])
        self.assertEqual(errors, [])


class InvalidHumanTests(unittest.TestCase):
    def test_human_must_be_one_segment(self) -> None:
        bad = dict(HUMAN)
        bad["participant_id"] = "owner.example"
        errors = _errors([bad, GROKBUILD])
        self.assertTrue(any("exactly one segment" in e for e in errors))

    def test_human_rejects_uppercase(self) -> None:
        bad = dict(HUMAN)
        bad["participant_id"] = "Owner-Example"
        errors = _errors([bad, GROKBUILD])
        self.assertTrue(any("must match ^[a-z0-9-]+$" in e for e in errors))


class PacOwnerTests(unittest.TestCase):
    def test_missing_pac_owner_fails(self) -> None:
        collaborator = _row(
            "jane-doe",
            "Jane Doe",
            "Human",
            "human",
            "jane@example.com",
            "owner-example",
            "Collaborator",
        )
        errors = _errors([collaborator, GROKBUILD])
        self.assertTrue(any("exactly one PASW Owner" in e for e in errors))

    def test_two_pac_owners_fail(self) -> None:
        other = _row(
            "other-owner",
            "Other",
            "Human",
            "human",
            "other@example.com",
            "",
            "PASW Owner",
        )
        errors = _errors([HUMAN, other, GROKBUILD])
        self.assertTrue(any("exactly one PASW Owner" in e for e in errors))

    def test_owner_equal_to_pid_is_not_pac_owner(self) -> None:
        bad = dict(HUMAN)
        bad["owner"] = "owner-example"
        errors = _errors([bad, GROKBUILD])
        self.assertTrue(any("exactly one PASW Owner" in e for e in errors))

    def test_empty_owner_on_non_owner_human_fails(self) -> None:
        jane = _row(
            "jane-doe",
            "Jane Doe",
            "Human",
            "human",
            "jane@example.com",
            "",
            "Collaborator",
        )
        errors = _errors([HUMAN, jane, GROKBUILD])
        self.assertTrue(any("empty owner is only allowed" in e for e in errors))


class InvalidAgentTests(unittest.TestCase):
    def test_agent_segment1_must_equal_owner(self) -> None:
        bad = dict(GROKBUILD)
        bad["participant_id"] = "other-owner.grokbuild"
        errors = _errors([HUMAN, bad])
        self.assertTrue(any("must equal owner" in e for e in errors))

    def test_agent_segment2_must_equal_platform(self) -> None:
        bad = dict(GROKBUILD)
        bad["participant_id"] = "owner-example.cursor"
        errors = _errors([HUMAN, bad])
        self.assertTrue(any("must equal platform" in e for e in errors))

    def test_duplicate_instance_token(self) -> None:
        a = _row(
            "owner-example.teamfoundry.morgan-001",
            "Morgan 001",
            "Agent",
            "teamfoundry",
            "a@example.com",
            "owner-example",
            "One",
        )
        b = _row(
            "owner-example.teamfoundry.morgan-001",
            "Morgan 001b",
            "Agent",
            "teamfoundry",
            "b@example.com",
            "owner-example",
            "Two",
        )
        errors = _errors([HUMAN, a, b])
        self.assertTrue(any("duplicate participant_id" in e for e in errors))

    def test_four_segments_rejected(self) -> None:
        bad = dict(GROKBUILD)
        bad["participant_id"] = "owner-example.grokbuild.desk.one"
        errors = _errors([HUMAN, bad])
        self.assertTrue(any("must be <owner>.<platform>" in e for e in errors))


class RosterFileTests(unittest.TestCase):
    def test_validate_roster_file_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roster.csv"
            with path.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(fh, fieldnames=HEADER)
                writer.writeheader()
                writer.writerow(HUMAN)
                writer.writerow(GROKBUILD)
            self.assertEqual(validate_roster_file(path, min_rows=2), [])


if __name__ == "__main__":
    unittest.main()
