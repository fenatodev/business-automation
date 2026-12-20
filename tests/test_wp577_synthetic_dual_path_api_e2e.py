"""WP-577 — Integrated synthetic recovery and inbound paths."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models import InternalTask
from app.services.followup import (
    FollowupConfig,
    _followup_configs,
    set_followup_config,
)
from app.services.scheduler import handle_followup_job
from conftest import TestingSessionLocal


@pytest.fixture(autouse=True)
def reset_followup_configs():
    _followup_configs.clear()
    yield
    _followup_configs.clear()


def test_synthetic_recovery_and_inbound_paths_reach_application_storage(
    client, admin_headers, operator_a_headers
):
    company_response = client.post(
        "/companies",
        json={"name": "WP-577 Synthetic", "slug": "wp577-synthetic"},
        headers=admin_headers,
    )
    assert company_response.status_code == 200, company_response.text
    company_id = company_response.json()["id"]

    opportunity_response = client.post(
        "/opportunities",
        json={
            "source": "manual",
            "external_url": "https://example.invalid/wp577-stale-opportunity",
            "title": "Oportunidade sintética estagnada",
            "description": "Ensaio local, sem cliente ou serviço externo.",
            "captured_at": (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(),
        },
        headers=operator_a_headers,
    )
    assert opportunity_response.status_code == 200, opportunity_response.text
    opportunity_id = opportunity_response.json()["id"]
    set_followup_config(FollowupConfig(company_id, stale_days=7))

    with TestingSessionLocal() as db:
        assert handle_followup_job({"scenario_ref": "SYN-WP577-RECOVERY"}, db=db) == 1
        assert handle_followup_job({"scenario_ref": "SYN-WP577-RECOVERY"}, db=db) == 0
        task = db.scalar(
            select(InternalTask).where(
                InternalTask.company_id == company_id,
                InternalTask.event_id.like(f"followup-{opportunity_id}-%"),
            )
        )
        assert task is not None
        assert task.status == "queued"
        assert task.payload["opportunity_id"] == opportunity_id

    tasks_response = client.get("/internal-tasks/", headers=operator_a_headers)
    assert tasks_response.status_code == 200, tasks_response.text
    tasks = tasks_response.json()
    assert len(tasks) == 1
    assert tasks[0]["event_id"].startswith(f"followup-{opportunity_id}-")
    assert tasks[0]["status"] == "queued"
    assert "payload" not in tasks[0]

    inbound_payload = {
        "channel": "web",
        "message": "Quero entender uma automação para minha empresa fictícia.",
        "event_id": "SYN-WP577-INBOUND-001",
    }
    first_inbound = client.post(
        "/review-queue/synthetic-trigger",
        json=inbound_payload,
        headers=operator_a_headers,
    )
    assert first_inbound.status_code == 201, first_inbound.text
    assert first_inbound.json()["status"] == "pending"

    replayed_inbound = client.post(
        "/review-queue/synthetic-trigger",
        json=inbound_payload,
        headers=operator_a_headers,
    )
    assert replayed_inbound.status_code == 201, replayed_inbound.text
    assert replayed_inbound.json()["id"] == first_inbound.json()["id"]

    queue_response = client.get("/review-queue/", headers=operator_a_headers)
    assert queue_response.status_code == 200, queue_response.text
    inbound_items = [
        item for item in queue_response.json()
        if item["event_id"] == inbound_payload["event_id"]
    ]
    assert len(inbound_items) == 1
    assert inbound_items[0]["status"] == "pending"
