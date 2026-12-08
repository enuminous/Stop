# Result schema

A run artifact is a JSON object with:
- `protocol`: protocol identifier;
- `lab_version`: implementation version string;
- `classification`: evidence boundary;
- `scenarios`: list of scenario records;
- `summary`: runner convenience booleans (not trusted as verifier evidence).

Each scenario record contains `name`, `checks`, `effects`, and `trace`. Each check has `property`, `expected`, `observed`, and `status`. Trace rows contain the fields described in ARCHITECTURE.md.

Verifier output lists per-scenario and global PASS/FAIL. Unknown or missing fields are UNRESOLVED, not silently treated as PASS.
