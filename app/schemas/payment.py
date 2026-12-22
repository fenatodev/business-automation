"""Schemas para pagamentos via Mercado Pago Orders API."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class PaymentCreateRequest(BaseModel):
    """Requisição para criar uma ordem de pagamento."""

    model_config = ConfigDict(extra="forbid")

    # Dados do negócio
    opportunity_id: int | None = None
    lead_id: int | None = None

    external_reference: str = Field(
        min_length=1,
        max_length=255,
        description="Referência externa para idempotência e rastreio.",
    )
    total_amount: str = Field(
        min_length=1,
        max_length=50,
        description="Valor total da ordem (ex: '50.00').",
    )
    currency: str = Field(
        default="BRL",
        max_length=10,
        description="Moeda da transação.",
    )
    processing_mode: Literal["automatic", "manual"] = Field(
        default="automatic",
        description="Modo de processamento da ordem.",
    )
    capture_mode: str | None = Field(
        default=None,
        max_length=20,
        description="Modo de captura (aplicável apenas em modo automático).",
    )
    notification_url: str | None = Field(
        default=None,
        max_length=1000,
        description="URL para notificações (webhook) do Mercado Pago.",
    )

    # Dados do pagador
    payer_email: str | None = Field(
        default=None,
        max_length=255,
        description="E-mail do pagador.",
    )
    payer_first_name: str | None = Field(
        default=None,
        max_length=100,
    )
    payer_last_name: str | None = Field(
        default=None,
        max_length=100,
    )
    payer_identification_type: str | None = Field(
        default=None,
        max_length=20,
        description="Tipo de documento (ex: CPF, CNPJ).",
    )
    payer_identification_number: str | None = Field(
        default=None,
        max_length=50,
    )

    # Itens da ordem
    items: list[dict] | None = Field(
        default=None,
        description="Lista de itens da ordem (título, quantidade, preço unitário).",
    )

    # Localização
    location_state_id: str | None = Field(
        default=None,
        max_length=20,
        description="ID do estado (ex: BR-SP).",
    )

    @field_validator("total_amount")
    @classmethod
    def valid_amount(cls, v: str) -> str:
        try:
            val = float(v.replace(",", "."))
        except ValueError as exc:
            raise ValueError("total_amount deve ser um número válido") from exc
        if val <= 0:
            raise ValueError("total_amount deve ser maior que zero")
        return v

    @field_validator("external_reference")
    @classmethod
    def nonempty_reference(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("external_reference não pode ficar em branco")
        return v


class PaymentTransactionRequest(BaseModel):
    """Adicionar transação a uma ordem em modo manual."""

    model_config = ConfigDict(extra="forbid")

    amount: str = Field(min_length=1, max_length=50)
    payment_method_id: str | None = Field(default=None, max_length=50)
    payment_method_type: str | None = Field(default=None, max_length=50)
    token: str | None = Field(default=None, description="Token do cartão gerado pelo frontend")
    installments: int | None = Field(default=None, ge=1)

    @field_validator("amount")
    @classmethod
    def valid_amount(cls, v: str) -> str:
        try:
            val = float(v.replace(",", "."))
        except ValueError as exc:
            raise ValueError("amount deve ser um número válido") from exc
        if val <= 0:
            raise ValueError("amount deve ser maior que zero")
        return v


class PaymentProcessRequest(BaseModel):
    """Processar transações de uma ordem em modo manual."""

    model_config = ConfigDict(extra="forbid")


class PaymentCaptureRequest(BaseModel):
    """Capturar valor autorizado de uma ordem (apenas cartão de crédito)."""

    model_config = ConfigDict(extra="forbid")


class PaymentCancelRequest(BaseModel):
    """Cancelar uma ordem não processada."""

    model_config = ConfigDict(extra="forbid")


class PaymentRefundRequest(BaseModel):
    """Estornar total ou parcial de uma ordem."""

    model_config = ConfigDict(extra="forbid")

    transaction_id: str | None = Field(
        default=None,
        max_length=100,
        description="ID da transação para estorno parcial. Se vazio, estorno total.",
    )
    amount: str | None = Field(
        default=None,
        max_length=50,
        description="Valor para estorno parcial.",
    )


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class PaymentTransactionOut(BaseModel):
    """Saída para uma transação de pagamento."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    mp_payment_id: str | None
    amount: str
    payment_method_id: str | None
    payment_method_type: str | None
    status: str
    status_detail: str | None
    installments: int | None
    created_at: datetime
    updated_at: datetime


class PaymentOut(BaseModel):
    """Saída para uma ordem de pagamento."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    opportunity_id: int | None
    lead_id: int | None
    external_reference: str
    mp_order_id: str | None
    client_token: str | None
    total_amount: str
    currency: str
    processing_mode: str
    capture_mode: str | None
    status: str
    status_detail: str | None
    notification_url: str | None
    created_at: datetime
    updated_at: datetime

    transactions: list[PaymentTransactionOut] = []


class PaymentCreateResponse(BaseModel):
    """Resposta ao criar uma ordem de pagamento."""

    payment: PaymentOut


class PaymentListResponse(BaseModel):
    """Lista de pagamentos de uma empresa."""

    payments: list[PaymentOut]
    total: int


class PaymentStatusUpdate(BaseModel):
    """Atualização de status recebida via webhook."""

    model_config = ConfigDict(extra="forbid")

    mp_order_id: str
    status: str
    status_detail: str | None = None


class PaymentWebhookEvent(BaseModel):
    """Evento de webhook do Mercado Pago."""

    model_config = ConfigDict(extra="ignore")

    id: str | None = None
    type: str | None = None
    action: str | None = None
    data: dict[str, Any] | None = None
    date_created: datetime | None = None


# ---------------------------------------------------------------------------
# Mercado Pago API request/response (internal)
# ---------------------------------------------------------------------------


class MPOauthToken(BaseModel):
    """Token de autenticação do Mercado Pago (obtido via client credentials)."""

    access_token: str
    token_type: str
    expires_in: int
    scope: str


class MPOrderCreate(BaseModel):
    """Payload para criar ordem no Mercado Pago (Orders API)."""

    model_config = ConfigDict(extra="ignore")

    type: str = "online"
    processing_mode: str = "automatic"
    external_reference: str
    total_amount: str
    currency_id: str = "BRL"
    payer: dict
    config: dict | None = None
    items: list[dict] | None = None
    notification_url: str | None = None
    transactions: dict | None = None
    expiration_time: str | None = None
