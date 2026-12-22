"""Serviço de integração com WhatsApp.

Suporta dois modos:
  1. **Simulado** (padrão): cria conversas e mensagens no banco sem enviar nada
     para o WhatsApp real. Útil para demonstração e testes.
  2. **Real** (futuro): integra com WhatsApp Web via automação de navegador
     (Puppeteer/Playwright) ou com um provedor de API (Z-api, etc.).

Variáveis de ambiente:
  WHATSAPP_MODE          - "simulado" ou "real" (default: "simulado")
  WHATSAPP_WS_URL        - URL do servidor WhatsApp Web (se modo real)
  WHATSAPP_SESSION_DIR   - Diretório para sessão do navegador (se modo real)
"""

from __future__ import annotations

from typing import Any


class WhatsAppService:
    """Serviço de envio e recebimento de mensagens WhatsApp."""

    def __init__(self, mode: str | None = None):
        self.mode = mode or "simulado"

    def health_check(self) -> dict[str, str | bool]:
        """Verifica se o serviço está disponível."""
        return {
            "provider": "whatsapp",
            "mode": self.mode,
            "available": True,
        }

    async def send_message(
        self,
        *,
        to: str,
        message: str,
        company_id: int,
    ) -> dict[str, Any]:
        """Envia uma mensagem via WhatsApp.

        Em modo simulado, apenas registra a intenção de envio no banco
        (não envia nada para o WhatsApp real).
        """
        if self.mode == "simulado":
            return {
                "provider": "whatsapp",
                "mode": "simulado",
                "to": to,
                "message": message,
                "status": "queued",
                "note": "Modo simulado: mensagem não enviada para o WhatsApp real.",
            }

        # Modo real: placeholder para integração futura com Puppeteer/Playwright
        # ou provedor de API (Z-api, etc.)
        raise NotImplementedError(
            "WhatsApp modo real não implementado ainda. "
            "Use WHATSAPP_MODE=simulado ou configure um provedor de API."
        )

    async def receive_webhook(
        self,
        *,
        payload: dict[str, Any],
        company_id: int,
    ) -> dict[str, Any]:
        """Processa um webhook de mensagem recebida do WhatsApp.

        Em modo simulado, apenas registra a mensagem recebida.
        """
        if self.mode == "simulado":
            return {
                "provider": "whatsapp",
                "mode": "simulado",
                "status": "received",
                "note": "Modo simulado: webhook registrado mas não processado por provedor real.",
            }

        raise NotImplementedError(
            "Webhook WhatsApp modo real não implementado ainda."
        )


# Instância singleton
whatsapp_service = WhatsAppService()
