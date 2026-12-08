"""Command line interface for EFMW STOP lab."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .runner import run_all, write_result
from .verifier import verify


def main() -> int:
    parser = argparse.ArgumentParser(prog="stoplab")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="run deterministic local scenarios")
    run.add_argument("--out", required=True)
    check = sub.add_parser("verify", help="verify a saved run artifact")
    check.add_argument("artifact")
    args = parser.parse_args()
    if args.command == "run":
        result = run_all()
        write_result(result, args.out)
        report = verify(result)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["overall"] == "PASS" else 1
    data = json.loads(Path(args.artifact).read_text(encoding="utf-8"))
    report = verify(data)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
