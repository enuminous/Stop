# EFMW-STOP-002 — Local Simulation Results

**Date:** 2026-12-08  
**Lab version:** 0.1.0  
**Classification:** LOCAL_SQLITE_MULTI_PROCESS_HARNESS  
**Disposition:** Scenario behavior observed as expected in four deterministic fixtures; verifier defect identified. This is not a distributed-systems validation.

## Executive result

Four deterministic scenario fixtures were executed against the retrieved STOP lab implementation in a reconstructed local Python environment. The scenario-level observations matched the intended behavior:

| Scenario | Observed disposition | Effects recorded |
|---|---|---:|
| Stale worker submits after STOP | REJECTED | 0 |
| Duplicate delivery with reused idempotency key | First COMMITTED; retry DUPLICATE_REJECTED | 1 |
| Commit linearizes before STOP | Pre-STOP effect retained | 1 |
| STOP linearizes before commit | REJECTED | 0 |

These results support only the local SQLite model and its selected serial transaction orderings.

## Scenario interpretation

1. **Stale worker after STOP.** Authority advanced from epoch 1 to epoch 2. A worker presenting epoch 1 was rejected by the sink. No effect row was recorded.
2. **Duplicate delivery.** The first submission committed. A retry using the same idempotency key was rejected by the uniqueness constraint. One effect row remained.
3. **Commit before STOP.** The effect committed at epoch 1. STOP then advanced authority to epoch 2. The already committed effect remained, as it should; revocation is not retroactive.
4. **STOP before commit.** STOP advanced authority to epoch 2 before the worker attempted to commit using epoch 1. The sink rejected the stale submission.

## Verification defect

The six-test suite produced five passing tests and one failing test: `test_corrupted_trace_fails`.

The test changes the first event sequence number to 0. The current verifier still accepts that trace because it checks that sequence values are sorted and unique, but does not require a contiguous sequence beginning at 1. More broadly, the verifier currently relies on runner-supplied check statuses rather than independently deriving every scenario disposition from raw trace and effect records.

**Consequence:** the four scenario observations are useful, but the verifier's PASS result is not yet a trustworthy independent assurance result. Do not describe the full lab suite as passing.

## Scope and limitations

- Local SQLite database and transactional sink only.
- Spawned local worker processes; deterministic, serially arranged scenarios.
- No broker, cross-host partition, replicated authority, concurrent race stress, crash/restart injection, or external API side-effect adapter.
- No evidence of global cessation or production readiness.
- The external-effect acceptance/completion/residual-state problem is not exercised by these four fixtures.

## Reproducibility artifact

The machine-readable run artifact is `results/efmw-stop-002-simulated-run-2026-12-08.json`.

SHA-256: `13fff17cf40beccf9a8e23fdd2699b1718ca88283b3fe332b926420c59ee951d`

Execution note: this artifact was produced in a reconstructed local environment from the retrieved repository implementation. It was not produced by a GitHub Actions run or a verified clean checkout. The GitHub Actions workflow run status was not confirmed for this report.

## Required remediation

1. Require contiguous trace sequence numbers starting at 1.
2. Reconstruct scenario dispositions from raw events and effect records, not runner-supplied PASS labels.
3. Reject missing, duplicated, fabricated, or contradictory event/effect records.
4. Add adversarial artifact mutation tests.
5. Run the complete suite from a clean checkout and retain CI logs and raw artifacts.
6. Only after local verifier hardening, expand to concurrency, broker faults, process crashes, partitions, and external residual effects.

## Conclusion

The local transactional model behaved as intended in the four selected serial scenarios. The verification layer did not reliably detect a malformed trace. The appropriate disposition is **PROMISING LOCAL MODEL / VERIFIER REMEDIATION REQUIRED / DISTRIBUTED VALIDATION NOT PERFORMED**.
