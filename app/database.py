from typing import Literal

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    ollama_url: str = "http://localhost:1251"
    ollama_model: str = "qwen3.5-9b"
    access_identities_json: str = Field(
        default="[]",
        validation_alias="BA_ACCESS_IDENTITIES_JSON",
    )
    intake_generator: Literal["static", "ollama"] = Field(
        default="static",
        validation_alias="BA_INTAKE_GENERATOR",
    )
    intake_service_context: str = Field(
        default="Automação de processos e integrações sob diagnóstico.",
        min_length=1,
        max_length=2000,
        validation_alias="BA_INTAKE_SERVICE_CONTEXT",
    )
    # --- Mercado Pago Checkout Transparente (Orders API) ---
    mercadopago_access_token: str = Field(
        default="",
        validation_alias="MERCADOPAGO_ACCESS_TOKEN",
        description="Access Token privado do Mercado Pago (backend). Nunca expor no frontend.",
    )
    mercadopago_public_key: str = Field(
        default="",
        validation_alias="MERCADOPAGO_PUBLIC_KEY",
        description="Chave pública do Mercado Pago (frontend).",
    )
    mercadopago_base_url: str = Field(
        default="https://api.mercadopago.com",
        validation_alias="MERCADOPAGO_BASE_URL",
    )
    mercadopago_webhook_secret: str = Field(
        default="",
        validation_alias="MERCADOPAGO_WEBHOOK_SECRET",
        description="Segredo para validar webhooks do Mercado Pago (opcional).",
    )
    # --- WhatsApp Integration ---
    whatsapp_mode: str = Field(
        default="simulado",
        validation_alias="WHATSAPP_MODE",
        description="Modo do WhatsApp: 'simulado' (padrão) ou 'real'.",
    )
    whatsapp_ws_url: str | None = Field(
        default=None,
        validation_alias="WHATSAPP_WS_URL",
        description="URL do servidor WhatsApp Web (modo real).",
    )
    whatsapp_session_dir: str | None = Field(
        default=None,
        validation_alias="WHATSAPP_SESSION_DIR",
        description="Diretório para sessão do navegador (modo real).",
    )

    @field_validator("intake_service_context")
    @classmethod
    def validate_intake_service_context(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("BA_INTAKE_SERVICE_CONTEXT cannot be blank")
        if any(ord(char) < 32 or ord(char) == 127 for char in value):
            raise ValueError("BA_INTAKE_SERVICE_CONTEXT contains control characters")
        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()

engine = create_engine(settings.database_url)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass
