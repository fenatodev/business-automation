"""In-memory job queue for async tasks (WP-532).

Provides a simple job queue with status tracking for async operations
like AI replies, summaries, and other background tasks.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from enum import Enum
from threading import Event, RLock, Thread
from typing import Any, Callable


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


def _persist_job(job: Job):
    """Persist a job to the SQLite store (WP-541)."""
    from app.services.job_store import job_store

    job_store.save(job)


class Job:
    def __init__(
        self,
        job_id: str | None = None,
        task_type: str = "generic",
        company_id: int | None = None,
        payload: dict[str, Any] | None = None,
        max_retries: int = 3,
        backoff_multiplier: float = 2.0,
    ):
        self.job_id = job_id or str(uuid.uuid4())
        self.task_type = task_type
        self.company_id = company_id
        self.payload = payload or {}
        self.status = JobStatus.PENDING
        self.result: Any = None
        self.error: str | None = None
        self.created_at = datetime.now(timezone.utc)
        self.started_at: datetime | None = None
        self.completed_at: datetime | None = None
        # WP-540 — retry with exponential backoff
        self.max_retries = max_retries
        self.retry_count = 0
        self.next_retry_at: datetime | None = None
        self.backoff_multiplier = backoff_multiplier


class JobQueue:
    """In-memory job queue with status tracking."""

    def __init__(self):
        self._jobs: dict[str, Job] = {}
        self._workers: list[Thread] = []
        self._handlers: dict[str, Callable[[Job], Any]] = {}
        self._recovery_checks: dict[str, Callable[[Job], bool]] = {}
        self._lock = RLock()
        self._active_job_ids: set[str] = set()
        self._scheduled_job_ids: set[str] = set()
        self._worker_stop = Event()
        self._worker_thread: Thread | None = None

    def register_handler(
        self,
        task_type: str,
        func: Callable[[Job], Any],
        *,
        can_recover: Callable[[Job], bool] | None = None,
    ) -> None:
        """Register a durable handler for a task type."""
        with self._lock:
            self._handlers[task_type] = func
            if can_recover is not None:
                self._recovery_checks[task_type] = can_recover
            else:
                self._recovery_checks.pop(task_type, None)

    def _can_recover(self, job: Job) -> bool:
        check = self._recovery_checks.get(job.task_type)
        return check(job) if check is not None else True

    def recover(self) -> None:
        """Restore persisted jobs and dispatch eligible registered tasks."""
        from app.services.job_store import job_store

        persisted_jobs = job_store.load_all()
        interrupted_jobs = []
        with self._lock:
            for job in persisted_jobs:
                self._jobs.setdefault(job.job_id, job)

            for job in self._jobs.values():
                if (
                    job.status == JobStatus.RUNNING
                    and job.job_id not in self._active_job_ids
                ):
                    job.status = JobStatus.FAILED
                    job.error = "Job interrupted during previous run"
                    job.completed_at = datetime.now(timezone.utc)
                    self._scheduled_job_ids.discard(job.job_id)
                    interrupted_jobs.append(job)
                elif (
                    job.status == JobStatus.PENDING
                    and job.task_type in self._handlers
                    and self._can_recover(job)
                ):
                    self._scheduled_job_ids.add(job.job_id)

        for job in interrupted_jobs:
            _persist_job(job)

        self.start_worker()
        self._dispatch_due_jobs()

    def start_worker(self) -> None:
        """Start the background dispatcher for due retries."""
        with self._lock:
            if self._worker_thread is not None and self._worker_thread.is_alive():
                return
            self._worker_stop.clear()
            self._worker_thread = Thread(target=self._worker_loop, daemon=True)
            self._worker_thread.start()

    def stop_worker(self) -> None:
        """Stop the background dispatcher without interrupting active jobs."""
        self._worker_stop.set()
        worker = self._worker_thread
        if worker is not None:
            worker.join(timeout=1)
        with self._lock:
            if self._worker_thread is worker and worker is not None and not worker.is_alive():
                self._worker_thread = None

    def _worker_loop(self) -> None:
        while not self._worker_stop.wait(0.1):
            self._dispatch_due_jobs()

    def _dispatch_due_jobs(self) -> None:
        now = datetime.now(timezone.utc)
        with self._lock:
            candidates = []
            for job_id in tuple(self._scheduled_job_ids):
                job = self._jobs.get(job_id)
                if job is None or job.status != JobStatus.PENDING:
                    self._scheduled_job_ids.discard(job_id)
                    continue
                if job.task_type not in self._handlers:
                    continue
                if not self._can_recover(job):
                    self._scheduled_job_ids.discard(job_id)
                    continue
                if job.next_retry_at is None or job.next_retry_at <= now:
                    candidates.append(job_id)

        for job_id in candidates:
            try:
                self.execute_job(job_id, _async=True)
            except (KeyError, ValueError):
                continue

    def create_job(
        self,
        task_type: str,
        company_id: int | None = None,
        payload: dict[str, Any] | None = None,
        max_retries: int = 3,
        backoff_multiplier: float = 2.0,
    ) -> Job:
        """Create a new job and add it to the queue."""
        job = Job(
            task_type=task_type,
            company_id=company_id,
            payload=payload,
            max_retries=max_retries,
            backoff_multiplier=backoff_multiplier,
        )
        with self._lock:
            self._jobs[job.job_id] = job
        try:
            _persist_job(job)
        except Exception:
            with self._lock:
                self._jobs.pop(job.job_id, None)
            raise
        return job

    def get_job(self, job_id: str) -> Job | None:
        """Get a job by ID."""
        with self._lock:
            return self._jobs.get(job_id)

    def list_jobs(
        self,
        company_id: int | None = None,
        status: JobStatus | None = None,
        limit: int = 20,
    ) -> list[Job]:
        """List jobs with optional filtering."""
        with self._lock:
            jobs = list(self._jobs.values())
        if company_id is not None:
            jobs = [j for j in jobs if j.company_id == company_id]
        if status is not None:
            jobs = [j for j in jobs if j.status == status]
        jobs.sort(key=lambda j: j.created_at, reverse=True)
        return jobs[:limit]

    def execute_job(
        self,
        job_id: str,
        func: Callable[..., Any] | None = None,
        *,
        _async: bool = True,
    ) -> Job:
        """Execute a job synchronously or asynchronously."""
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise KeyError(f"Job {job_id} not found")
            if job.status != JobStatus.PENDING:
                raise ValueError("Only pending jobs can be executed")

            registered_handler = self._handlers.get(job.task_type)
            if func is None:
                if registered_handler is None:
                    raise ValueError("No handler registered for this job type")

                def execute_registered_handler(**_payload):
                    return registered_handler(job)

                execution_func = execute_registered_handler
            else:
                execution_func = func
                if registered_handler is None:
                    self._handlers[job.task_type] = (
                        lambda persisted_job, handler=func: handler(
                            **persisted_job.payload
                        )
                    )
            self._scheduled_job_ids.discard(job_id)
            previous_state = (
                job.status,
                job.started_at,
                job.error,
                job.completed_at,
                job.next_retry_at,
            )
            job.status = JobStatus.RUNNING
            job.started_at = datetime.now(timezone.utc)
            job.error = None
            job.completed_at = None
            job.next_retry_at = None
            try:
                _persist_job(job)
            except Exception:
                (
                    job.status,
                    job.started_at,
                    job.error,
                    job.completed_at,
                    job.next_retry_at,
                ) = previous_state
                raise

            self._active_job_ids.add(job_id)
            if _async:
                thread = Thread(
                    target=self._run_job,
                    args=(job, execution_func),
                    daemon=True,
                )
                self._workers.append(thread)

        if _async:
            thread.start()
            return job
        return self._run_job(job, execution_func)

    def _run_job(self, job: Job, func: Callable[..., Any]) -> Job:
        """Run a job function and update status."""
        persisted = False
        try:
            try:
                job.result = func(**job.payload)
                job.status = JobStatus.COMPLETED
                job.error = None
            except Exception as exc:
                job.error = str(exc)
                if job.retry_count < job.max_retries:
                    job.retry_count += 1
                    backoff_seconds = self._calculate_backoff(
                        job.retry_count, job.backoff_multiplier
                    )
                    job.next_retry_at = datetime.now(timezone.utc).replace(
                        microsecond=0
                    ) + timedelta(seconds=backoff_seconds)
                    job.status = JobStatus.PENDING
                    job.started_at = None
                    job.completed_at = None
                else:
                    job.status = JobStatus.FAILED
            if job.status in (JobStatus.COMPLETED, JobStatus.FAILED):
                job.completed_at = datetime.now(timezone.utc)
            _persist_job(job)
            persisted = True
        finally:
            with self._lock:
                self._active_job_ids.discard(job.job_id)
                if (
                    persisted
                    and job.status == JobStatus.PENDING
                    and job.task_type in self._handlers
                    and self._can_recover(job)
                ):
                    self._scheduled_job_ids.add(job.job_id)
        return job

    @staticmethod
    def _calculate_backoff(retry_count: int, multiplier: float) -> float:
        """Calculate exponential backoff delay in seconds.

        Formula: multiplier ^ (retry_count - 1)
        Example: multiplier=2.0 → 1s, 2s, 4s, 8s, ...
        """
        return multiplier ** (retry_count - 1)

    def cleanup_completed(self, older_than_seconds: int = 3600) -> int:
        """Remove completed/failed jobs older than the threshold."""
        from app.services.job_store import job_store

        cutoff = datetime.now(timezone.utc).timestamp() - older_than_seconds
        with self._lock:
            to_remove = [
                jid
                for jid, job in self._jobs.items()
                if job.completed_at
                and job.completed_at.timestamp() < cutoff
                and job.status in (JobStatus.COMPLETED, JobStatus.FAILED)
            ]
            removed = 0
            for jid in to_remove:
                removed += int(job_store.delete(jid))
                del self._jobs[jid]
        return removed

    def get_pending_retries(self) -> list[Job]:
        """Get jobs that are scheduled for retry (next_retry_at <= now)."""
        now = datetime.now(timezone.utc)
        with self._lock:
            return [
                job
                for job in self._jobs.values()
                if job.status == JobStatus.PENDING
                and job.next_retry_at is not None
                and job.next_retry_at <= now
            ]

    def retry_job(self, job_id: str) -> Job:
        """Manually retry a failed job, resetting its state for re-execution.

        Returns the job ready to be re-executed. Raises KeyError if not found.
        Raises ValueError if the job is not in FAILED status.
        """
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise KeyError(f"Job {job_id} not found")
            if job.status != JobStatus.FAILED:
                raise ValueError(
                    f"Job {job_id} is in {job.status.value} status, not FAILED"
                )
            if (
                job.task_type in self._handlers
                and not self._can_recover(job)
            ):
                raise ValueError("Job is not eligible for retry")
            job.status = JobStatus.PENDING
            job.error = None
            job.result = None
            job.started_at = None
            job.completed_at = None
            job.next_retry_at = None
            _persist_job(job)
            if job.task_type in self._handlers:
                self._scheduled_job_ids.add(job_id)
        return job


# Global job queue instance
job_queue = JobQueue()
