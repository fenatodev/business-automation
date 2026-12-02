from datetime import datetime, timedelta, timezone
from threading import Event
import time

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.lifecycle import _can_recover_agent_reply
import app.services.job_store as job_store_module
from app.routers.jobs import job_queue
from app.services.job_queue import Job, JobQueue, JobStatus
from app.services.job_store import JobStore


@pytest.fixture
def isolated_job_store(tmp_path, monkeypatch):
    store = JobStore(db_path=tmp_path / "jobs.db")
    monkeypatch.setattr(job_store_module, "job_store", store)
    return store


def _wait_for_status(queue, job_id, status, timeout=2):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        job = queue.get_job(job_id)
        if job is not None and job.status == status:
            return job
        time.sleep(0.01)
    return queue.get_job(job_id)


def _wait_for_stored_status(store, job_id, status, timeout=2):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        job = store.get(job_id)
        if job is not None and job.status == status:
            return job
        time.sleep(0.01)
    return store.get(job_id)


def test_execute_job_persists_running_before_handler(isolated_job_store):
    queue = JobQueue()
    job = queue.create_job("agent_reply", company_id=1)
    observed_status = None

    def handler():
        nonlocal observed_status
        persisted = isolated_job_store.get(job.job_id)
        observed_status = persisted.status
        return "synthetic reply"

    queue.execute_job(job.job_id, handler, _async=False)

    assert observed_status == JobStatus.RUNNING
    assert job.status == JobStatus.COMPLETED


def test_recover_rehydrates_and_runs_registered_pending_job(isolated_job_store):
    job = Job(task_type="agent_reply", company_id=1, payload={"value": "synthetic"})
    isolated_job_store.save(job)
    queue = JobQueue()
    completed = Event()

    def handler(recovered_job):
        assert recovered_job.payload["value"] == "synthetic"
        completed.set()
        return "synthetic result"

    queue.register_handler("agent_reply", handler)
    try:
        queue.recover()

        assert completed.wait(timeout=2)
        recovered = _wait_for_status(queue, job.job_id, JobStatus.COMPLETED)
        assert recovered is not None
        assert recovered.status == JobStatus.COMPLETED
        assert recovered.result == "synthetic result"
        persisted = _wait_for_stored_status(
            isolated_job_store,
            job.job_id,
            JobStatus.COMPLETED,
        )
        assert persisted.status == JobStatus.COMPLETED
    finally:
        queue.stop_worker()


def test_application_startup_recovers_agent_reply(
    isolated_job_store, monkeypatch, operator_a_headers
):
    from app.routers import companies

    monkeypatch.setattr(
        "app.services.agent.generate_agent_reply",
        lambda **kwargs: "Recovered synthetic reply",
    )
    monkeypatch.setattr(companies, "_record_agent_call", lambda *args, **kwargs: None)

    job = Job(
        task_type="agent_reply",
        company_id=1,
        payload={
            "conversation_id": 1,
            "message": "synthetic message",
            "history": [],
            "_company_id": 1,
            "_recovery_version": 1,
        },
    )
    isolated_job_store.save(job)

    with TestClient(app) as client:
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline:
            response = client.get(
                f"/operator/jobs/{job.job_id}",
                headers=operator_a_headers,
            )
            if response.json()["status"] == "completed":
                break
            time.sleep(0.01)

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert response.json()["result"] == "Recovered synthetic reply"


def test_recover_does_not_replay_interrupted_running_job(isolated_job_store):
    job = Job(task_type="agent_reply", company_id=1)
    job.status = JobStatus.RUNNING
    job.started_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    isolated_job_store.save(job)
    queue = JobQueue()
    executed = Event()
    queue.register_handler("agent_reply", lambda _job: executed.set())

    try:
        queue.recover()

        recovered = queue.get_job(job.job_id)
        assert recovered is not None
        assert recovered.status == JobStatus.FAILED
        assert recovered.error == "Job interrupted during previous run"
        assert not executed.is_set()
        assert isolated_job_store.get(job.job_id).status == JobStatus.FAILED
    finally:
        queue.stop_worker()


def test_recover_leaves_legacy_agent_reply_without_marker_inert(isolated_job_store):
    job = Job(
        task_type="agent_reply",
        company_id=1,
        payload={
            "conversation_id": 1,
            "message": "synthetic message",
            "history": [],
            "_company_id": 1,
        },
    )
    isolated_job_store.save(job)
    queue = JobQueue()
    executed = Event()
    queue.register_handler(
        "agent_reply",
        lambda _job: executed.set(),
        can_recover=_can_recover_agent_reply,
    )

    try:
        queue.recover()
        time.sleep(0.1)

        assert queue.get_job(job.job_id).status == JobStatus.PENDING
        assert not executed.is_set()
    finally:
        queue.stop_worker()


def test_retry_rejects_legacy_agent_reply_without_recovery_marker(
    isolated_job_store
):
    queue = JobQueue()
    job = queue.create_job(
        task_type="agent_reply",
        company_id=1,
        payload={
            "conversation_id": 1,
            "message": "synthetic message",
            "history": [],
            "_company_id": 1,
        },
    )
    job.status = JobStatus.FAILED
    isolated_job_store.save(job)
    queue.register_handler(
        "agent_reply",
        lambda _job: None,
        can_recover=_can_recover_agent_reply,
    )

    with pytest.raises(ValueError, match="not eligible"):
        queue.retry_job(job.job_id)

    assert job.status == JobStatus.FAILED
    assert isolated_job_store.get(job.job_id).status == JobStatus.FAILED


def test_recovery_leaves_unregistered_task_types_inert(isolated_job_store):
    job = Job(task_type="unknown_task", company_id=1)
    isolated_job_store.save(job)
    queue = JobQueue()
    executed = Event()
    queue.register_handler("agent_reply", lambda _job: executed.set())

    try:
        queue.recover()
        time.sleep(0.1)

        assert queue.get_job(job.job_id).status == JobStatus.PENDING
        assert not executed.is_set()
    finally:
        queue.stop_worker()


def test_recovery_waits_until_retry_backoff_is_due(isolated_job_store):
    job = Job(task_type="agent_reply", company_id=1)
    job.next_retry_at = datetime.now(timezone.utc) + timedelta(milliseconds=200)
    isolated_job_store.save(job)
    queue = JobQueue()
    executed = Event()
    queue.register_handler("agent_reply", lambda _job: executed.set())

    try:
        queue.recover()

        assert not executed.wait(timeout=0.05)
        assert executed.wait(timeout=2)
        assert _wait_for_status(queue, job.job_id, JobStatus.COMPLETED).status == JobStatus.COMPLETED
    finally:
        queue.stop_worker()


def test_cleanup_removes_persisted_jobs(isolated_job_store):
    queue = JobQueue()
    job = Job(task_type="agent_reply", company_id=1)
    job.status = JobStatus.COMPLETED
    job.completed_at = datetime.now(timezone.utc) - timedelta(hours=2)
    isolated_job_store.save(job)
    try:
        queue.recover()
        removed = queue.cleanup_completed(older_than_seconds=3600)

        assert removed == 1
        assert queue.get_job(job.job_id) is None
        assert isolated_job_store.get(job.job_id) is None
    finally:
        queue.stop_worker()


def test_operator_cannot_create_agent_reply_through_generic_jobs(
    client, operator_a_headers
):
    response = client.post(
        "/operator/jobs",
        headers=operator_a_headers,
        json={
            "task_type": "agent_reply",
            "payload": {
                "conversation_id": 1,
                "message": "synthetic message",
                "history": [],
            },
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize("company_id", [2, None])
@pytest.mark.parametrize("endpoint", ["status", "retry"])
def test_operator_job_routes_hide_unassigned_and_cross_tenant_jobs(
    client, operator_a_headers, company_id, endpoint
):
    job = job_queue.create_job("agent_reply", company_id=company_id)
    job.status = JobStatus.FAILED

    if endpoint == "status":
        response = client.get(
            f"/operator/jobs/{job.job_id}",
            headers=operator_a_headers,
        )
    else:
        response = client.post(
            f"/operator/jobs/{job.job_id}/retry",
            headers=operator_a_headers,
        )

    assert response.status_code == 404


def test_operator_job_status_sanitizes_internal_error(client, operator_a_headers):
    job = job_queue.create_job("agent_reply", company_id=1)
    job.status = JobStatus.FAILED
    job.error = "synthetic internal exception detail"

    response = client.get(
        f"/operator/jobs/{job.job_id}",
        headers=operator_a_headers,
    )

    assert response.status_code == 200
    assert response.json()["error"] == "Job failed"
    assert "synthetic internal exception detail" not in response.text