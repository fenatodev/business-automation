"""Router de pagamentos via Mercado Pago Checkout Transparente (Orders API).

Endpoints:
  POST   /payments                          - Criar ordem de pagamento
  GET    /payments                          - Listar pagamentos da empresa
  GET    /payments/{payment_id}             - Detalhe de um pagamento
  POST   /payments/{payment_id}/process     - Processar transações (modo manual)
  POST   /payments/{payment_id}/capture     - Capturar valor autorizado
  POST   /payments/{payment_id}/cancel      - Cancelar ordem não processada
  POST   /payments/{payment_id}/refund      - Estornar total/parcial
  POST   /payments/webhook                  - Webhook de notificações do MP
  GET    /payments/public-config            - Config pública para o frontend
"""

from __future__ import annotations

import json as _json
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.auth import AccessIdentity
from app.dependencies import (
    ensure_company_match,
    get_db,
    get_current_identity,
    require_operator,
)
from app.database import settings
from app.models import Company, Lead, Opportunity
from app.models.payment import Payment, PaymentTransaction
from app.schemas.payment import (
    PaymentCancelRequest,
    PaymentCaptureRequest,
    PaymentCreateRequest,
    PaymentListResponse,
    PaymentOut,
    PaymentProcessRequest,
    PaymentRefundRequest,
    PaymentTransactionRequest,
    PaymentWebhookEvent,
)
from app.services.mercadopago import MercadoPagoError, mercadopago_service

router = APIRouter()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _get_tenant_payment(db: Session, payment_id: int, company_id: int) -> Payment:
    payment = db.scalar(
        select(Payment)
        .options(selectinload(Payment.transactions))
        .where(
            Payment.id == payment_id,
            Payment.company_id == company_id,
        )
    )
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment


def _payment_to_out(payment: Payment) -> PaymentOut:
    return PaymentOut.model_validate(payment)


def _json_safe(value: Any) -> str | None:
    """Serializa um valor para JSON seguro para armazenamento em campo Text."""
    if value is None:
        return None
    try:
        return _json.dumps(value, ensure_ascii=False, default=str)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/payments",
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_payment(
    payload: PaymentCreateRequest,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Cria uma ordem de pagamento no Mercado Pago (Orders API)."""

    company_id = identity.company_id or 0
    ensure_company_match(identity, company_id)

    # Valida links de oportunidade/lead (regra: um ou outro, não ambos)
    if payload.opportunity_id is not None and payload.lead_id is not None:
        raise HTTPException(
            status_code=400,
            detail="Payment cannot belong to both opportunity and lead",
        )

    if payload.opportunity_id is not None:
        opportunity = db.scalar(
            select(Opportunity).where(
                Opportunity.id == payload.opportunity_id,
                Opportunity.company_id == company_id,
            )
        )
        if opportunity is None:
            raise HTTPException(status_code=404, detail="Opportunity not found")

    # Verifica lead (se informado)
    if payload.lead_id is not None:
        lead = db.scalar(
            select(Lead).where(
                Lead.id == payload.lead_id,
                Lead.company_id == company_id,
            )
        )
        if lead is None:
            raise HTTPException(status_code=404, detail="Lead not found")

    # Verifica idempotência por external_reference
    existing = db.scalar(
        select(Payment).where(
            Payment.company_id == company_id,
            Payment.external_reference == payload.external_reference,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Payment with this external_reference already exists",
        )

    # Monta dados do pagador
    payer: dict[str, Any] = {}
    if payload.payer_email:
        payer["email"] = payload.payer_email
    if payload.payer_first_name or payload.payer_last_name:
        payer["first_name"] = payload.payer_first_name or ""
        payer["last_name"] = payload.payer_last_name or ""
    if payload.payer_identification_type or payload.payer_identification_number:
        identification: dict[str, str] = {}
        if payload.payer_identification_type:
            identification["type"] = payload.payer_identification_type
        if payload.payer_identification_number:
            identification["number"] = payload.payer_identification_number
        payer["identification"] = identification

    # Monta itens
    items = payload.items or [
        {
            "title": "Pagamento",
            "quantity": 1,
            "unit_price": payload.total_amount,
        }
    ]

    # Config
    config: dict[str, Any] | None = None
    if payload.location_state_id:
        config = {"location": {"state_id": payload.location_state_id}}

    # Chama o Mercado Pago
    try:
        mp_result = await mercadopago_service.create_order(
            external_reference=payload.external_reference,
            total_amount=payload.total_amount,
            currency=payload.currency,
            processing_mode=payload.processing_mode,
            capture_mode=payload.capture_mode,
            payer=payer if payer else None,
            items=items,
            notification_url=payload.notification_url,
            config=config,
        )
    except MercadoPagoError as exc:
        raise HTTPException(
            status_code=502 if exc.status_code else 503,
            detail=f"Mercado Pago error: {exc}",
        ) from exc

    mp_order_id = mp_result.get("id")
    client_token = mp_result.get("client_token")
    status_value = mp_result.get("status", "created")
    status_detail = mp_result.get("status_detail")

    # Persiste no banco
    new_payment = Payment(
        company_id=company_id,
        opportunity_id=payload.opportunity_id,
        lead_id=payload.lead_id,
        external_reference=payload.external_reference,
        mp_order_id=mp_order_id,
        client_token=client_token,
        total_amount=payload.total_amount,
        currency=payload.currency,
        processing_mode=payload.processing_mode,
        capture_mode=payload.capture_mode,
        status=status_value,
        status_detail=status_detail,
        mp_response=_json_safe(mp_result),
        notification_url=payload.notification_url,
    )
    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return _payment_to_out(new_payment)


@router.get("/payments", response_model=PaymentListResponse)
def list_payments(
    company_id: int | None = None,
    status: str | None = Query(default=None),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Lista pagamentos da empresa autenticada (tenant isolation)."""

    effective_company_id = identity.company_id or 0
    if company_id is not None:
        ensure_company_match(identity, company_id)
        effective_company_id = company_id

    query = select(Payment).where(Payment.company_id == effective_company_id)
    if status:
        query = query.where(Payment.status == status)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.execute(
        query.options(selectinload(Payment.transactions))
        .offset(offset)
        .limit(limit)
    ).scalars().all()

    return PaymentListResponse(
        payments=[_payment_to_out(p) for p in rows],
        total=total,
    )


@router.get("/payments/public-config")
def get_public_config(
    identity: AccessIdentity = Depends(get_current_identity),
):
    """Retorna configuração pública para expor ao frontend (chave pública, etc.)."""

    return mercadopago_service.get_public_config()


@router.get("/payments/{payment_id}", response_model=PaymentOut)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Obtém detalhe de um pagamento da empresa autenticada."""

    company_id = identity.company_id or 0
    payment = _get_tenant_payment(db, payment_id, company_id)
    return _payment_to_out(payment)


@router.post("/payments/{payment_id}/process", response_model=PaymentOut)
async def process_payment(
    payment_id: int,
    _payload: PaymentProcessRequest,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Processa transações de uma ordem em modo manual."""

    company_id = identity.company_id or 0
    payment = _get_tenant_payment(db, payment_id, company_id)

    if payment.processing_mode != "manual":
        raise HTTPException(
            status_code=400,
            detail="Process is only available in manual mode",
        )

    if not payment.mp_order_id:
        raise HTTPException(status_code=400, detail="Payment has no Mercado Pago order")

    try:
        mp_result = await mercadopago_service.process_transaction(payment.mp_order_id)
    except MercadoPagoError as exc:
        raise HTTPException(
            status_code=502 if exc.status_code else 503,
            detail=f"Mercado Pago error: {exc}",
        ) from exc

    payment.status = mp_result.get("status", payment.status)
    payment.status_detail = mp_result.get("status_detail", payment.status_detail)
    payment.mp_response = _json_safe(mp_result)
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return _payment_to_out(payment)


@router.post("/payments/{payment_id}/capture", response_model=PaymentOut)
async def capture_payment(
    payment_id: int,
    _payload: PaymentCaptureRequest,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Captura o valor autorizado de uma ordem (apenas cartão de crédito)."""

    company_id = identity.company_id or 0
    payment = _get_tenant_payment(db, payment_id, company_id)

    if not payment.mp_order_id:
        raise HTTPException(status_code=400, detail="Payment has no Mercado Pago order")

    try:
        mp_result = await mercadopago_service.capture_order(payment.mp_order_id)
    except MercadoPagoError as exc:
        raise HTTPException(
            status_code=502 if exc.status_code else 503,
            detail=f"Mercado Pago error: {exc}",
        ) from exc

    payment.status = mp_result.get("status", payment.status)
    payment.status_detail = mp_result.get("status_detail", payment.status_detail)
    payment.mp_response = _json_safe(mp_result)
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return _payment_to_out(payment)


@router.post("/payments/{payment_id}/cancel", response_model=PaymentOut)
async def cancel_payment(
    payment_id: int,
    _payload: PaymentCancelRequest,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Cancela uma ordem que ainda não foi processada/finalizada."""

    company_id = identity.company_id or 0
    payment = _get_tenant_payment(db, payment_id, company_id)

    if not payment.mp_order_id:
        raise HTTPException(status_code=400, detail="Payment has no Mercado Pago order")

    try:
        mp_result = await mercadopago_service.cancel_order(payment.mp_order_id)
    except MercadoPagoError as exc:
        raise HTTPException(
            status_code=502 if exc.status_code else 503,
            detail=f"Mercado Pago error: {exc}",
        ) from exc

    payment.status = mp_result.get("status", payment.status)
    payment.status_detail = mp_result.get("status_detail", payment.status_detail)
    payment.mp_response = _json_safe(mp_result)
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return _payment_to_out(payment)


@router.post("/payments/{payment_id}/refund", response_model=PaymentOut)
async def refund_payment(
    payment_id: int,
    payload: PaymentRefundRequest,
    db: Session = Depends(get_db),
    identity: AccessIdentity = Depends(require_operator),
):
    """Estorna total ou parcial de uma ordem."""

    company_id = identity.company_id or 0
    payment = _get_tenant_payment(db, payment_id, company_id)

    if not payment.mp_order_id:
        raise HTTPException(status_code=400, detail="Payment has no Mercado Pago order")

    try:
        mp_result = await mercadopago_service.refund_order(
            payment.mp_order_id,
            transaction_id=payload.transaction_id,
            amount=payload.amount,
        )
    except MercadoPagoError as exc:
        raise HTTPException(
            status_code=502 if exc.status_code else 503,
            detail=f"Mercado Pago error: {exc}",
        ) from exc

    payment.status = mp_result.get("status", payment.status)
    payment.status_detail = mp_result.get("status_detail", payment.status_detail)
    payment.mp_response = _json_safe(mp_result)
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return _payment_to_out(payment)


@router.post("/payments/webhook", status_code=status.HTTP_200_OK)
async def mercadopago_webhook(
    request: Request,
    db: Session = Depends(get_db),
):
    """Recebe notificações (webhook) do Mercado Pago sobre mudanças de status."""

    body = await request.json()
    event = PaymentWebhookEvent.model_validate(body)

    # O Mercado Pago envia notificações sobre mudanças de pagamento/ordem.
    # Extrai o ID da ordem do payload.
    data = event.data or {}
    mp_order_id: str | None = None

    if isinstance(data, dict):
        mp_order_id = data.get("id")

    # Fallback: tentar campos alternativos
    if not mp_order_id and isinstance(data, dict):
        resource = (
            data.get("resource")
            or data.get("resource_id")
            or data.get("merchant_order_id")
        )
        if isinstance(resource, str):
            mp_order_id = resource

    if not mp_order_id:
        raise HTTPException(status_code=400, detail="Unable to determine order ID from webhook")

    # Busca a ordem no Mercado Pago para confirmar o status real
    mp_order: dict[str, Any] = {}
    try:
        mp_order = await mercadopago_service.get_order(mp_order_id)
    except MercadoPagoError:
        # Se não conseguir confirmar com o MP, ainda assim processa o evento
        mp_order = {}

    # Atualiza o pagamento no banco
    payment = db.scalar(select(Payment).where(Payment.mp_order_id == mp_order_id))
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found for this order")

    new_status = mp_order.get("status", event.status or payment.status)
    new_detail = mp_order.get("status_detail", event.status_detail or payment.status_detail)

    payment.status = new_status
    payment.status_detail = new_detail
    payment.mp_response = _json_safe(mp_order) if mp_order else _json_safe(body)
    db.add(payment)
    db.commit()

    return {"received": True, "order_id": mp_order_id, "status": new_status}
