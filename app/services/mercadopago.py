"""Serviço de integração com o Mercado Pago Checkout Transparente (Orders API).

Implementa integração com a Orders API do Mercado Pago para criar ordens de
pagamento, processar transações, capturar, cancelar e estornar valores.

Variáveis de ambiente necessárias:
  MERCADOPAGO_ACCESS_TOKEN   - Access Token privado (backend, nunca expor no frontend)
  MERCADOPAGO_PUBLIC_KEY     - Chave pública (frontend)
  MERCADOPAGO_BASE_URL       - URL base da API (default: https://api.mercadopago.com)
  MERCADOPAGO_WEBHOOK_SECRET - Segredo para validar webhooks (opcional)
"""

from __future__ import annotations

import json as _json
from datetime import datetime, timezone
from typing import Any

import httpx

from app.database import settings


class MercadoPagoError(Exception):
    """Erro retornado pela API do Mercado Pago."""

    def __init__(self, message: str, status_code: int | None = None, response: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response or {}


class MercadoPagoService:
    """Cliente para a Orders API do Mercado Pago."""

    def __init__(
        self,
        access_token: str | None = None,
        base_url: str | None = None,
    ):
        self.access_token = access_token or getattr(settings, "mercadopago_access_token", None) or ""
        self.base_url = (base_url or getattr(settings, "mercadopago_base_url", None) or "https://api.mercadopago.com").rstrip("/")
        self.public_key = getattr(settings, "mercadopago_public_key", None) or ""

        if not self.access_token:
            # Sem token: o serviço funciona em modo simulado (não faz chamadas reais)
            self._simulated = True
        else:
            self._simulated = False

    # ------------------------------------------------------------------
    # Helpers internos
    # ------------------------------------------------------------------

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _request(
        self,
        method: str,
        path: str,
        json_body: dict | None = None,
        params: dict | None = None,
    ) -> dict:
        if self._simulated:
            raise MercadoPagoError(
                "MERCADOPAGO_ACCESS_TOKEN não configurado. Modo simulado desabilitado.",
                status_code=None,
            )

        url = f"{self.base_url}{path}"
        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.request(
                    method,
                    url,
                    headers=self._headers(),
                    json=json_body,
                    params=params,
                )
            except httpx.HTTPError as exc:
                raise MercadoPagoError(f"Erro de conexão com Mercado Pago: {exc}") from exc

        if response.status_code >= 400:
            detail = ""
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            raise MercadoPagoError(
                f"Erro {response.status_code} da API do Mercado Pago",
                status_code=response.status_code,
                response=detail if isinstance(detail, dict) else {"raw": detail},
            )

        try:
            return response.json()
        except Exception:
            return {"raw": response.text}

    # ------------------------------------------------------------------
    # Ordens (Orders API)
    # ------------------------------------------------------------------

    async def create_order(
        self,
        *,
        external_reference: str,
        total_amount: str,
        currency: str = "BRL",
        processing_mode: str = "automatic",
        capture_mode: str | None = None,
        payer: dict | None = None,
        items: list[dict] | None = None,
        notification_url: str | None = None,
        config: dict | None = None,
        transactions: dict | None = None,
        expiration_time: str | None = None,
    ) -> dict:
        """Cria uma ordem de pagamento no Mercado Pago (Orders API)."""

        body: dict[str, Any] = {
            "type": "online",
            "processing_mode": processing_mode,
            "external_reference": external_reference,
            "total_amount": total_amount,
            "currency_id": currency,
        }

        if payer:
            body["payer"] = payer
        if items:
            body["items"] = items
        if notification_url:
            body["notification_url"] = notification_url
        if config:
            body["config"] = config
        if transactions:
            body["transactions"] = transactions
        if expiration_time:
            body["expiration_time"] = expiration_time

        # capture_mode só se aplica em modo automático
        if capture_mode and processing_mode == "automatic":
            body["capture_mode"] = capture_mode

        return await self._request("POST", "/checkout/orders", json_body=body)

    async def get_order(self, mp_order_id: str) -> dict:
        """Obtém os detalhes de uma ordem no Mercado Pago."""
        return await self._request("GET", f"/checkout/orders/{mp_order_id}")

    async def search_orders(
        self,
        *,
        external_reference: str | None = None,
        status: str | None = None,
        offset: int = 0,
        limit: int = 50,
    ) -> dict:
        """Busca ordens no Mercado Pago com filtros."""
        params: dict[str, Any] = {"offset": offset, "limit": limit}
        if external_reference:
            params["external_reference"] = external_reference
        if status:
            params["status"] = status
        return await self._request("GET", "/checkout/orders/search", params=params)

    async def capture_order(self, mp_order_id: str) -> dict:
        """Captura o valor autorizado de uma ordem (apenas cartão de crédito)."""
        return await self._request("POST", f"/checkout/orders/{mp_order_id}/capture")

    async def cancel_order(self, mp_order_id: str) -> dict:
        """Cancela uma ordem que ainda não foi processada/finalizada."""
        return await self._request("POST", f"/checkout/orders/{mp_order_id}/cancel")

    async def refund_order(
        self,
        mp_order_id: str,
        *,
        transaction_id: str | None = None,
        amount: str | None = None,
    ) -> dict:
        """Estorna total ou parcial de uma ordem."""
        body: dict[str, Any] = {}
        if transaction_id:
            body["transaction_id"] = transaction_id
        if amount:
            body["amount"] = amount
        return await self._request("POST", f"/checkout/orders/{mp_order_id}/refunds", json_body=body)

    # ------------------------------------------------------------------
    # Transações (modo manual)
    # ------------------------------------------------------------------

    async def process_transaction(self, mp_order_id: str) -> dict:
        """Processa transações criadas em modo manual."""
        return await self._request("POST", f"/checkout/orders/{mp_order_id}/process")

    async def add_transaction(
        self,
        mp_order_id: str,
        *,
        amount: str,
        payment_method_id: str | None = None,
        payment_method_type: str | None = None,
        token: str | None = None,
        installments: int | None = None,
    ) -> dict:
        """Adiciona uma transação a uma ordem em modo manual."""
        body: dict[str, Any] = {"amount": amount}
        if payment_method_id:
            body["payment_method_id"] = payment_method_id
        if payment_method_type:
            body["payment_method_type"] = payment_method_type
        if token:
            body["token"] = token
        if installments:
            body["installments"] = installments
        return await self._request(
            "POST",
            f"/checkout/orders/{mp_order_id}/transactions",
            json_body=body,
        )

    # ------------------------------------------------------------------
    # Utilitários
    # ------------------------------------------------------------------

    def health_check(self) -> dict[str, Any]:
        """Verifica se o serviço está configurado (não chama a API real)."""
        return {
            "provider": "mercadopago",
            "configured": bool(self.access_token and not self._simulated),
            "simulated": self._simulated,
            "base_url": self.base_url,
        }

    def get_public_config(self) -> dict[str, str | None]:
        """Retorna configuração pública segura para expor ao frontend."""
        return {
            "public_key": self.public_key or None,
            "base_url": self.base_url,
        }


# Instância singleton (será recriada com as variáveis de ambiente ao iniciar)
mercadopago_service = MercadoPagoService()
