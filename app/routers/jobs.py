# Job Queue router – expose errors and status

"""API endpoints for accessing sanitized job status, especially failures.

- `GET /jobs/{job_id}/error` – retrieve a generic failure notice for a failed job.
- `GET /jobs` – list jobs (optional filters) – already available via JobQueue but exposed here.
- `GET /jobs/pending-retries` – list jobs scheduled for retry.
- `POST /jobs/{job_id}/retry` – manually retry a failed job.
- `POST /jobs/cleanup` – remove completed/failed jobs older than a threshold.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status as http_status
from app.auth import AccessIdentity
from app.dependencies import require_admin, require_operator
from app.services.job_queue import Job, job_queue, JobStatus

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _job_summary(job: Job) -> dict[str, object]:
    return {
        "job_id": job.job_id,
        "task_type": job.task_type,
        "status": job.status.value,
        "created_at": job.created_at,
        "started_at": job.started_at,
        "completed_at": job.completed_at,
        "retry_count": job.retry_count,
        "max_retries": job.max_retries,
        "next_retry_at": job.next_retry_at,
    }


@router.get("/")
def list_jobs(
    company_id: int | None = None,
    status: JobStatus | None = None,
    limit: int = 20,
    identity: AccessIdentity = Depends(require_operator),
):
    """List jobs for the authenticated operator's company."""
    if company_id is not None and company_id != identity.company_id:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="Forbidden",
        )

    jobs = job_queue.list_jobs(
        company_id=identity.company_id,
        status=status,
        limit=limit,
    )
    return [_job_summary(job) for job in jobs]


@router.get("/pending-retries")
def list_pending_retries(
    identity: AccessIdentity = Depends(require_operator),
):
    """List jobs that are scheduled for retry.
    """
    jobs = [
        job
        for job in job_queue.get_pending_retries()
        if job.company_id == identity.company_id
    ]
    return [_job_summary(job) for job in jobs]


@router.post("/{job_id}/retry", response_model=dict)
def retry_job(
    job_id: str,
    _: AccessIdentity = Depends(require_admin),
):
    """Manually retry a failed job.

    Returns a safe summary of the updated job.
    """
    try:
        job = job_queue.retry_job(job_id)
    except KeyError:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        ) from None
    except ValueError:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="Job cannot be retried",
        ) from None
    return _job_summary(job)


@router.post("/cleanup", response_model=int)
def cleanup_jobs(
    older_than_seconds: int = Query(default=3600, ge=0),
    _: AccessIdentity = Depends(require_admin),
):
    """Remove completed/failed jobs older than the given threshold.

    Admin-only global maintenance action; returns the number of jobs removed.
    """
    return job_queue.cleanup_completed(older_than_seconds)


@router.get("/{job_id}/error", response_model=str)
def get_job_error(
    job_id: str,
    identity: AccessIdentity = Depends(require_operator),
):
    """Return a generic failure notice for a failed job.

    Returns 404 if job not found or no error.
    """
    job = job_queue.get_job(job_id)
    if job is None or job.company_id != identity.company_id:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )
    if job.status != JobStatus.FAILED:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="Job did not fail",
        )
    if not job.error:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="No error recorded",
        )
    return "Job failed"
