from contextlib import asynccontextmanager


def _run_recovered_agent_reply(job):
    from app.routers.conversations import run_agent_reply

    payload = dict(job.payload)
    payload["_company_id"] = job.company_id
    return run_agent_reply(**payload)


def _can_recover_agent_reply(job):
    payload = job.payload
    return (
        job.company_id is not None
        and type(payload.get("conversation_id")) is int
        and isinstance(payload.get("message"), str)
        and isinstance(payload.get("history"), list)
        and payload.get("_company_id") == job.company_id
        and payload.get("_recovery_version") == 1
    )


@asynccontextmanager
async def application_lifespan(_app):
    from app.services.job_queue import job_queue

    job_queue.register_handler(
        "agent_reply",
        _run_recovered_agent_reply,
        can_recover=_can_recover_agent_reply,
    )
    try:
        job_queue.recover()
        yield
    finally:
        job_queue.stop_worker()