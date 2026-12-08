"""Worker process entry point; cached epoch can intentionally become stale."""
from .ledger import commit_effect


def worker_commit(db_path: str, worker_id: str, cached_epoch: int,
                  idempotency_key: str, payload: str, result_queue) -> None:
    result_queue.put(commit_effect(db_path, worker_id, cached_epoch,
                                   idempotency_key, payload))
