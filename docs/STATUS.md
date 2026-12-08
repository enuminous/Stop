# Lab status

**Release:** 0.1.0 (initial repository scaffold and local implementation)

**Implementation included:** local SQLite transactional authority/effect sink, spawned worker processes, deterministic scenario runner, JSON result export, and artifact verifier.

**Execution status:** not yet run in the publication environment. Do not report tests as passing until the documented commands have been executed from a clean checkout.

**Known limitations:** single local SQLite database; serially selected transaction orders; no broker, multi-host network, replicated authority, external side-effect adapter, crash injection, or concurrent stress matrix.

**Next milestone:** run clean-checkout tests, preserve raw artifacts, then add broker fault injection and concurrent schedules.
