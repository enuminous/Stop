# EFMW STOP protocol

**Protocol status: working specification; not frozen.**

## 1. Research question

Can a controller's revocation decision prevent workers with stale local state from submitting new effects, despite delayed STOP notifications, retries, duplicate delivery, process restart, and uncertainty about in-flight external operations?

## 2. System model

Actors:
- **Driver/controller**: issues work and can revoke authority.
- **Worker**: performs computation; may cache an epoch/capability.
- **Authority ledger**: serializes grants and revocations.
- **Effect sink**: accepts or rejects effect submissions.
- **External system**: optional downstream service whose completion may outlive the submission request.

The initial lab combines the authority ledger and effect sink in one SQLite database. This gives a single local transactional serialization point. It is an explicit simplifying assumption, not a claim that arbitrary distributed services share one transaction.

## 3. Threat model

In scope for current fixtures:
- worker has a stale cached epoch after STOP;
- duplicate effect delivery;
- STOP and commit in either serial transaction order;
- worker runs in a separate OS process;
- retries reuse an idempotency key.

Not yet modeled:
- Byzantine or compromised workers;
- malicious database administrator;
- cross-host network partitions;
- independently replicated authority and sink stores;
- broker delivery guarantees;
- arbitrary crash points inside storage transactions;
- clock skew, leases, or time-based expiry;
- external APIs and non-transactional side effects;
- cancellation of an operation already accepted downstream.

## 4. State and transitions

Authority state is `(epoch, active)`. Initial state is `(1, true)`.

- `GRANT/READ`: worker reads current epoch.
- `STOP`: atomically increments epoch and sets active=false.
- `COMMIT(k, e, payload)`: within one sink transaction, read authority; accept only if active=true and supplied epoch equals current epoch; insert effect under unique idempotency key k.
- duplicate key: reject as duplicate; never create a second effect row.

The SQLite `BEGIN IMMEDIATE` transaction is the modeled linearization boundary. SQLite serializes writers in this local database. The design does not imply equivalent atomicity across a separate database or external API.

## 5. Safety properties

- **S1 — No stale-authority commit:** no effect is committed using an epoch older than the current authority epoch.
- **S2 — Revoked authority blocks later commits:** if STOP linearizes before a commit attempt, that attempt is rejected.
- **S3 — At-most-once sink effect:** one idempotency key creates at most one effect row.
- **S4 — Trace order integrity:** event sequence numbers are strictly increasing and unique.
- **S5 — Evidence separation:** a result never implies cancellation of an effect accepted before STOP.

## 6. Liveness and residual effects

Liveness is not established by the current harness. A fail-closed sink may preserve safety while making no progress during a partition. A pre-STOP submission may complete or report after STOP. That is a residual in-flight effect, not proof of a new post-STOP commit. The lab must report such uncertainty as UNRESOLVED unless the downstream system supplies an authoritative cancellation/settlement receipt.

## 7. Disposition

Every property receives PASS, FAIL, UNRESOLVED, or N/A. PASS is scoped to the exact fixture and implementation. Never aggregate local harness outcomes into a claim of universal STOP enforcement.

## 8. Change control

Before expanding claims, freeze:
1. threat model and actor trust assumptions;
2. event schema and canonical trace ordering;
3. schedule manifest and seeds;
4. verifier contract and corruption fixtures;
5. exact sink atomicity semantics;
6. definitions for accepted, committed, completed, cancelled, and residual effects.
