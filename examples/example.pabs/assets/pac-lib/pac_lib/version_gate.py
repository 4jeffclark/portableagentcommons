"""Version gate for the Portable Agent Commons spec."""

import argparse
import json
from pathlib import Path

TARGET_FORMAT_VERSION = "0.0-draft"


def _key(version):
    draft = version.endswith("-draft")
    core = version[:-6] if draft else version
    parts = [int(p) for p in core.split(".")]
    parts += [0] * (3 - len(parts))
    return tuple(parts), not draft


def version_gate(model, spec_version):
    if model == "legacy":
        status = "stop"
    else:
        spec = _key(spec_version)
        target = _key(TARGET_FORMAT_VERSION)
        if spec < target:
            status = "stop"
        elif spec > target:
            status = "spec-wins"
        else:
            status = "match"
    messages = {
        "stop": "PAC Manager requires the aligned spec.",
        "match": "The spec matches the target format version.",
        "spec-wins": "The spec is newer and wins; report any mismatches.",
    }
    return {
        "status": status,
        "target": TARGET_FORMAT_VERSION,
        "spec": spec_version,
        "message": messages[status],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=["legacy", "aligned"])
    parser.add_argument("version")
    args = parser.parse_args()
    result = version_gate(args.model, args.version)
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["status"] == "stop" else 0)
