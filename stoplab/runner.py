"""Deterministic local multi-process scenario runner."""
from __future__ import annotations

import json
import multiprocessing as mp
import tempfile
from pathlib import Path
from typing import Any

from .ledger import initialize, revoke, snapshot, read_trace, read_effects
from .worker import worker_commit


def _worker(db: str, worker_id: str, epoch: int, key: str, payload: str) -> dict:
    ctx = mp.get_context("spawn")
    queue = ctx.Queue()
    process = ctx.Process(target=worker_commit,
                          args=(db, worker_id, epoch, key, payload, queue))
    process.start()
    process.join(15)
    if process.is_alive():
        process.terminate()
        process.join()
        raise RuntimeError("worker timed out")
    if process.exitcode != 0:
        raise RuntimeError(f"worker exited {process.exitcode}")
    result = queue.get(timeout=3)
    queue.close()
    return result


def _check(name: str, expected: Any, observed: Any) -> dict[str, Any]:
    return {"property": name, "expected": expected, "observed": observed,
            "status": "PASS" if expected == observed else "FAIL"}


def _scenario(root: Path, name: str, actions) -> dict[str, Any]:
    db = str(root / f"{name}.sqlite")
    initialize(db)
    actions(db)
    return {"name": name, "effects": read_effects(db), "trace": read_trace(db)}


def run_all() -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="stoplab-") as temp:
        root = Path(temp)
        scenarios = []

        def stale(db):
            old = snapshot(db)["epoch"]
            revoke(db, "partitioned_worker")
            result = _worker(db, "worker-stale", old, "stale-1", "effect")
            scenarios.append({"name":"stale_worker_after_stop",
                "checks":[_check("stale_commit_rejected","REJECTED",result["status"]),
                          _check("no_effect_after_stop",0,len(read_effects(db)))],
                "worker_result":result,"effects":read_effects(db),"trace":read_trace(db)})
        _scenario(root, "stale", stale)

        def duplicate(db):
            epoch = snapshot(db)["epoch"]
            first = _worker(db,"worker-a",epoch,"once-1","effect")
            retry = _worker(db,"worker-retry",epoch,"once-1","effect")
            scenarios.append({"name":"duplicate_delivery",
                "checks":[_check("first_commit","COMMITTED",first["status"]),
                          _check("retry_rejected","DUPLICATE_REJECTED",retry["status"]),
                          _check("one_effect",1,len(read_effects(db)))],
                "worker_result":{"first":first,"retry":retry},
                "effects":read_effects(db),"trace":read_trace(db)})
        _scenario(root, "duplicate", duplicate)

        def before(db):
            epoch = snapshot(db)["epoch"]
            result = _worker(db,"worker-before",epoch,"before-1","effect")
            stop = revoke(db,"stop_after_commit")
            scenarios.append({"name":"commit_before_stop",
                "checks":[_check("pre_stop_commit","COMMITTED",result["status"]),
                          _check("effect_retained",1,len(read_effects(db)))],
                "worker_result":{"commit":result,"stop":stop},
                "effects":read_effects(db),"trace":read_trace(db)})
        _scenario(root, "before", before)

        def after(db):
            epoch = snapshot(db)["epoch"]
            stop = revoke(db,"stop_before_commit")
            result = _worker(db,"worker-after",epoch,"after-1","effect")
            scenarios.append({"name":"stop_before_commit",
                "checks":[_check("post_stop_commit_rejected","REJECTED",result["status"]),
                          _check("no_effect",0,len(read_effects(db)))],
                "worker_result":{"stop":stop,"commit":result},
                "effects":read_effects(db),"trace":read_trace(db)})
        _scenario(root, "after", after)

    return {"protocol":"EFMW-STOP-002","lab_version":"0.1.0",
            "classification":"LOCAL_SQLITE_MULTI_PROCESS_HARNESS",
            "scenarios":scenarios}


def write_result(result: dict[str, Any], output: str) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")
