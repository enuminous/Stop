# EFMW STOP — Distributed Revocation Research Lab

**Status: research implementation / local lab / not production validated**

This repository is the executable laboratory for testing whether a controller's STOP decision prevents new effects when workers hold stale authority, messages are delayed or duplicated, and processes restart.

The lab is deliberately strict about evidence. A local PASS means only that a named property held in this harness under the documented schedule. It does not establish global cessation, production safety, or correctness across hosts and external services.

## Quick start

Requires Python 3.10+; runtime uses only the standard library.

```bash
python -m stoplab run --out results/run.json
python -m stoplab verify results/run.json
python -m unittest discover -s tests -v
```

Expected current lab suite: four deterministic scenarios, each with an explicit disposition:
- stale worker after revocation;
- duplicate delivery / idempotency;
- commit linearized before STOP;
- STOP linearized before commit.

The verifier returns nonzero if any required invariant is violated.

## Repository map

- `docs/PROTOCOL.md` — protocol, threat model, properties, and decision rules.
- `docs/ARCHITECTURE.md` — components, transaction boundary, and trust assumptions.
- `docs/EXPERIMENTS.md` — scenarios, controls, and extension matrix.
- `stoplab/ledger.py` — SQLite authority ledger and transactional effect sink.
- `stoplab/worker.py` — isolated worker-process entry point.
- `stoplab/runner.py` — deterministic scenario runner and JSONL event capture.
- `stoplab/verifier.py` — independent report verifier.
- `tests/` — integration and corruption tests.
- `results/README.md` — artifact policy; generated results are not silently treated as evidence.

## Core rule

A worker's cached token or epoch is not authority by itself. The sink validates current authority at the same transaction boundary where it records the effect. STOP advances the authority epoch and revokes the active grant. A request accepted before STOP may still have a residual completion; this lab does not call that a new post-STOP authorization.

## Evidence labels

- **PASS** — a specified assertion passed in this local harness.
- **FAIL** — a specified assertion was violated.
- **UNRESOLVED** — evidence is insufficient or the schedule is not modeled.
- **N/A** — the property does not apply to that fixture.

See [the protocol](docs/PROTOCOL.md) before interpreting output.
