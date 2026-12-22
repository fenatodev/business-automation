"""Modelos de dados para pagamentos via Mercado Pago."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Payment(Base):
    """Registro de uma ordem de pagamento criada via Mercado Pago Orders API.

    Uma Payment representa uma intent de pagamento vinculada a uma oportunidade
    ou lead da empresa. Ela armazena o ID da ordem no Mercado Pago, o status,
    o valor e outras informações necessárias para conciliação.
    """

    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "external_reference",
            name="uq_payments_company_external_reference",
        ),
        Index("ix_payments_company_status", "company_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        nullable=False,
        index=True,
    )

    # Link opcional com oportunidade e/ou lead (regra: um ou outro, não ambos)
    opportunity_id: Mapped[int | None] = mapped_column(
        ForeignKey("opportunities.id"),
        nullable=True,
        index=True,
    )
    lead_id: Mapped[int | None] = mapped_column(
        ForeignKey("leads.id"),
        nullable=True,
        index=True,
    )

    # Identificador externo gerado pelo sistema (para idempotência e rastreio)
    external_reference: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    # ID da ordem no Mercado Pago
    mp_order_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        unique=True,
        index=True,
    )

    # Client token gerado em modo manual (para o frontend finalizar o pagamento)
    client_token: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Valor total da ordem (em centavos ou como string monetária)
    total_amount: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Moeda (default BRL)
    currency: Mapped[str] = mapped_column(
        String(10),
        default="BRL",
        nullable=False,
    )

    # Modo de processamento: "automatic" ou "manual"
    processing_mode: Mapped[str] = mapped_column(
        String(20),
        default="automatic",
        nullable=False,
    )

    # Modo de captura: aplicável apenas em modo automático
    capture_mode: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    # Status da ordem no Mercado Pago: created, processed, approved, cancelled, etc.
    status: Mapped[str] = mapped_column(
        String(30),
        default="created",
        nullable=False,
        index=True,
    )

    # Status detalhado retornado pelo MP
    status_detail: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # Dados brutos da resposta do MP (para auditoria e conciliação)
    mp_response: Mapped[dict | None] = mapped_column(
        Text,
        nullable=True,
    )

    # URL de notificação (webhook) configurada
    notification_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    # Relacionamento com transações
    transactions: Mapped[list["PaymentTransaction"]] = relationship(
        back_populates="payment",
        cascade="all, delete-orphan",
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    __table_args__ = (
        *__table_args__,
        CheckConstraint(
            "processing_mode IN ('automatic', 'manual')",
            name="ck_payments_processing_mode",
        ),
    )


class PaymentTransaction(Base):
    """Transações individuais dentro de uma ordem de pagamento.

    Uma ordem pode conter múltiplas transações (ex: pagamento parcial com
    cartão + boleto, ou múltiplos cartões).
    """

    __tablename__ = "payment_transactions"
    __table_args__ = ()

    id: Mapped[int] = mapped_column(primary_key=True)

    payment_id: Mapped[int] = mapped_column(
        ForeignKey("payments.id"),
        nullable=False,
        index=True,
    )

    payment: Mapped["Payment"] = relationship(back_populates="transactions")

    # ID do pagamento no Mercado Pago
    mp_payment_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        unique=True,
        index=True,
    )

    # Valor da transação
    amount: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # Meio de pagamento: credit_card, debit_card, boleto, pix, etc.
    payment_method_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )
    payment_method_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    # Status da transação
    status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        nullable=False,
    )
    status_detail: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # Número de parcelas (para cartão de crédito)
    installments: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    # Dados brutos da resposta do MP
    mp_response: Mapped[dict | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
