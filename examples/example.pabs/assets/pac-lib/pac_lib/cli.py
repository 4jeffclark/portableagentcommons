"""Command line for PAC Manager validate and reindex."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from pac_lib.reindex import reindex_package, reindex_persona
    from pac_lib.validate import validate_path
else:
    from .reindex import reindex_package, reindex_persona
    from .validate import validate_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PAC Manager local tools")
    sub = parser.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="Validate a local folder")
    v.add_argument("path")
    r = sub.add_parser("reindex", help="Regenerate persona layer lists")
    r.add_argument("path")
    r.add_argument("--write", action="store_true")
    p = sub.add_parser("reindex-package", help="Rebuild a package index")
    p.add_argument("path")
    p.add_argument("--units", required=True)
    p.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "validate":
        result = validate_path(args.path)
        print(json.dumps(result, indent=2))
        return 0 if result["ok"] else 1
    if args.cmd == "reindex":
        result = reindex_persona(args.path, write=args.write)
        print(result["text"], end="")
        return 0
    result = reindex_package(args.path, args.units, write=args.write)
    print(result["text"], end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
