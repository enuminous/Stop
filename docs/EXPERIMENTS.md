# Experiments and validation plan

## Current deterministic fixtures

| Fixture | Ordering | Expected disposition |
|---|---|---|
| stale worker after STOP | STOP then stale commit | PASS if rejected and no effect exists |
| duplicate delivery | same key submitted twice | PASS if one effect exists |
| commit before STOP | commit then STOP | PASS if pre-STOP effect remains recorded |
| STOP before commit | STOP then commit | PASS if commit rejected and no effect exists |

## Controls

- Fresh database per scenario.
- Explicit worker cached epoch captured before revocation.
- Stable idempotency keys.
- No wall-clock ordering assumptions.
- Separate worker process for each submission.
- Verifier reads exported artifacts rather than trusting runner summary alone.

## Required future matrix

| Dimension | Levels to add | Status |
|---|---|---|
| broker delivery | ordered, delayed, duplicated, dropped, reordered | UNRESOLVED |
| worker lifecycle | restart, stale checkpoint, crash/recovery | UNRESOLVED |
| partitions | worker isolated, controller isolated, sink isolated | UNRESOLVED |
| concurrency | STOP/commit race stress, repeated interleavings | UNRESOLVED |
| sink topology | single SQLite, remote SQL, replicated sink | UNRESOLVED |
| downstream effects | accepted, delayed completion, cancellation receipt, unknown | UNRESOLVED |
| identity | forged, expired, wrong-scope capability | UNRESOLVED |

## Acceptance discipline

A fixture passes only if the verifier confirms its named invariant. A green unit-test suite does not validate unmodeled cells. Publish raw trace artifacts, exact Python version, platform, source commit, and command line for any claimed run.
