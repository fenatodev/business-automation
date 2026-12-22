"""Testes para a integração com Mercado Pago (Orders API).

Estes testes validam a camada de API de pagamentos usando o modo simulado
(sem access token configurado), garantindo que os endpoints respondem
corretamente mesmo quando o Mercado Pago não está disponível.
"""

import pytest


class TestPaymentsPublicConfig:
    """Testes para o endpoint de configuração pública."""

    def test_public_config_returns_public_key(self, client, operator_a_headers):
        """GET /payments/public-config deve retornar a chave pública configurada."""
        response = client.get("/payments/public-config", headers=operator_a_headers)
        print(f"\nDEBUG public-config: status={response.status_code}, body={response.text[:300]}")
        assert response.status_code == 200
        data = response.json()
        assert "public_key" in data
        assert "base_url" in data


class TestCreatePaymentWithoutToken:
    """Testes para criação de pagamento sem access token do Mercado Pago."""

    def test_create_payment_returns_503_when_no_token(
        self, client, operator_a_headers
    ):
        """POST /payments sem MERCADOPAGO_ACCESS_TOKEN deve retornar 503."""
        payload = {
            "external_reference": "order_test_001",
            "total_amount": "50.00",
            "currency": "BRL",
            "processing_mode": "automatic",
        }
        response = client.post(
            "/payments", json=payload, headers=operator_a_headers
        )
        print(f"\nDEBUG create-payment: status={response.status_code}, body={response.text[:300]}")
        assert response.status_code == 503
        data = response.json()
        assert "Mercado Pago" in data["detail"] or "não configurado" in data["detail"]


class TestListPayments:
    """Testes para listagem de pagamentos."""

    def test_list_payments_empty(self, client, operator_a_headers):
        """GET /payments deve retornar lista vazia quando não há pagamentos."""
        response = client.get("/payments", headers=operator_a_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["payments"] == []
        assert data["total"] == 0

    def test_list_payments_requires_auth(self, client):
        """GET /payments sem token deve retornar 401."""
        response = client.get("/payments")
        assert response.status_code == 401

    def test_list_payments_tenant_isolation(
        self, client, operator_a_headers
    ):
        """GET /payments com company_id diferente deve ser bloqueado."""
        response = client.get(
            "/payments?company_id=2", headers=operator_a_headers
        )
        # Operador da empresa 1 não deve ver pagamentos da empresa 2
        assert response.status_code in (403, 400)


class TestPaymentValidation:
    """Testes de validação de entrada."""

    def test_create_payment_missing_fields(
        self, client, operator_a_headers
    ):
        """POST /payments com campos obrigatórios ausentes deve retornar 422."""
        response = client.post(
            "/payments", json={"company_id": 1}, headers=operator_a_headers
        )
        assert response.status_code == 422

    def test_create_payment_zero_amount(
        self, client, operator_a_headers
    ):
        """POST /payments com total_amount zero deve retornar 422."""
        payload = {
            "external_reference": "order_test_002",
            "total_amount": "0",
            "currency": "BRL",
            "processing_mode": "automatic",
        }
        response = client.post(
            "/payments", json=payload, headers=operator_a_headers
        )
        assert response.status_code == 422

    def test_create_payment_opportunity_and_lead(
        self, client, operator_a_headers
    ):
        """POST /payments não pode ter opportunity_id e lead_id ao mesmo tempo."""
        payload = {
            "external_reference": "order_test_003",
            "total_amount": "100.00",
            "opportunity_id": 1,
            "lead_id": 2,
            "processing_mode": "automatic",
        }
        response = client.post(
            "/payments", json=payload, headers=operator_a_headers
        )
        assert response.status_code == 400
        data = response.json()
        assert "both opportunity and lead" in data["detail"]
