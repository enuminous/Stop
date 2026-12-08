# Lab status

**Release:** 0.1.0 (initial repository scaffold and local implementation)

**Implementation included:** local SQLite transactional authority/effect sink, spawned worker processes, deterministic scenario runner, JSON result export, and artifact verifier.

## Latest simulation — 2026-12-08

Four deterministic local scenarios were executed in a reconstructed local environment. The observed behavior matched the intended model in all four: stale worker rejected after STOP; duplicate delivery rejected with one effect retained; pre-STOP commit retained; post-STOP stale commit rejected.

**Verifier defect found:** the six-test suite had five passes and one failure (`test_corrupted_trace_fails`). The verifier accepts a trace whose first sequence number is changed to zero. It also relies on runner-supplied check statuses rather than independently reconstructing all dispositions. Therefore the verifier is not yet adequate for independent assurance.

**Published report:** [EFMW-STOP-002 simulation results](../reports/EFMW-STOP-002-SIMULATION-RESULTS-2026-12-08.md)

**Published artifact:** [Machine-readable simulation result](../results/efmw-stop-002-simulated-run-2026-12-08.json)

**Artifact SHA-256:** `13fff17cf40beccf9a8e23fdd2699b1718ca88283b3fe332b926420c59ee951d`

**Execution qualification:** reconstructed local environment using retrieved repository implementation; not a verified clean-checkout run and not a GitHub Actions run. CI status was not confirmed. Do not describe the full test suite as passing.

## Known limitations

Single local SQLite database; serially selected transaction orders; no broker, multi-host network, replicated authority, external side-effect adapter, crash injection, or concurrent stress matrix. No global cessation or production-readiness claim is supported.

## Next milestone

Repair and strengthen the independent verifier, add adversarial artifact mutation tests, and run the full suite from a clean checkout with retained CI logs. Only then expand to broker fault injection, concurrent schedules, crash/restart, partitions, and external residual-effect fixtures.
