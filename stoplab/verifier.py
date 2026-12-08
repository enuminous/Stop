"""Independent verifier for exported STOP lab artifacts."""
from __future__ import annotations

import json
import sys
from pathlib import Path


def verify(data: dict) -> dict:
    results = []
    for scenario in data.get("scenarios", []):
        checks = scenario.get("checks")
        trace = scenario.get("trace")
        effects = scenario.get("effects")
        if not isinstance(checks, list) or not isinstance(trace, list) or not isinstance(effects, list):
            results.append({"scenario":scenario.get("name","<unknown>"),"status":"UNRESOLVED",
                            "reason":"missing checks, trace, or effects"})
            continue
        seqs = [event.get("seq") for event in trace]
        trace_ok = all(isinstance(s,int) for s in seqs) and seqs == sorted(set(seqs))
        invariant_checks = [c.get("status") == "PASS" for c in checks]
        # Recompute sink-level properties from event/effect records.
        committed = [e for e in trace if e.get("kind") == "EFFECT_COMMITTED"]
        unique_keys = [e.get("idempotency_key") for e in effects]
        keys_ok = len(unique_keys) == len(set(unique_keys))
        stale_ok = all(e.get("capability_epoch") == e.get("committed_epoch")
                       for e in effects)
        ok = trace_ok and keys_ok and stale_ok and all(invariant_checks)
        results.append({"scenario":scenario.get("name"),"status":"PASS" if ok else "FAIL",
                        "trace_order":trace_ok,"unique_effect_keys":keys_ok,
                        "effect_epoch_consistency":stale_ok,
                        "runner_checks_pass":all(invariant_checks),
                        "commit_events":len(committed)})
    overall = "PASS" if results and all(r["status"]=="PASS" for r in results) else "FAIL"
    return {"classification":data.get("classification","UNKNOWN"),
            "overall":overall,"scenarios":results}


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python -m stoplab verify RESULT.json", file=sys.stderr)
        return 2
    data = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    report = verify(data)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
