"""Router de webhooks do WhatsApp.

Recebe mensagens entrantes do WhatsApp (modo simulado ou real) e
registra no banco de dados como conversas/mensagens.

Endpoints:
  POST   /webhooks/whatsapp     - Recebe webhook de mensagem do WhatsApp
  GET    /webhooks/whatsapp/status - Status da integração WhatsApp
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.auth import AccessIdentity
from app.dependencies import get_db, get_current_identity
from app.database import settings
from app.services.whatsapp import whatsapp_service

router = APIRouter(prefix="/webhooks")


@router.get("/whatsapp/status")
def whatsapp_status(
    identity: AccessIdentity = Depends(get_current_identity),
):
    """Retorna o status da integração WhatsApp."""

    return whatsapp_service.health_check()


@router.post("/whatsapp", status_code=status.HTTP_200_OK)
async def whatsapp_webhook(
    payload: dict[str, Any],
    identity: AccessIdentity = Depends(get_current_identity),
):
    """Recebe webhook de mensagem do WhatsApp.

    Em modo simulado, apenas registra o evento. Em modo real, processa
    a mensagem recebida do provedor.
    """

    company_id = identity.company_id or 0

    try:
        result = await whatsapp_service.receive_webhook(
            payload=payload,
            company_id=company_id,
        )
    except NotImplementedError as exc:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=str(exc),
        ) from exc

    return result
