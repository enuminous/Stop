# Architecture

## Runtime flow

1. Runner initializes an isolated SQLite database.
2. Worker process receives a cached epoch and a requested idempotency key.
3. Worker calls the sink function.
4. Sink opens a write transaction, reads current authority, validates active state and epoch, then inserts the effect.
5. STOP transaction advances epoch and deactivates authority.
6. Event rows and effect rows are exported into the result artifact.
7. Verifier recomputes invariants from exported events and scenario assertions.

## Transactional boundary

The effect sink performs authority validation and effect insertion under one `BEGIN IMMEDIATE` transaction. This avoids a time-of-check/time-of-use gap inside this SQLite model. If authority and sink were separate services, this property would require a different protocol (e.g. fencing enforced by the sink, transactional outbox/inbox, or an equivalent linearizable authorization service).

## Process isolation

Workers are spawned using Python's `multiprocessing` spawn context. Each receives an immutable cached epoch. The database file is shared locally. This is process isolation, not host or network isolation.

## Trace schema

Each event contains:
- `seq`: SQLite autoincrement sequence;
- `kind`: event kind;
- `worker_id`: nullable actor;
- `capability_epoch`: nullable epoch presented by worker;
- `authority_epoch`: authoritative epoch observed or established;
- `detail`: compact event detail.

The runner exports scenario-level results and event traces as JSON. The verifier checks invariants independently of the scenario helper's boolean summary.
