"""Ed25519 approval signing for the trusted approver environment only."""

from __future__ import annotations

import hashlib
import json
import os
import time
from typing import Any

from app.services.approval_gate import SignedApprovalEd25519


class Ed25519Signer:
    """Creates Ed25519 approvals outside the executor environment."""

    def __init__(self, private_key_pem: bytes):
        if not private_key_pem:
            raise ValueError("Private key PEM must not be empty")

        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import (
            Ed25519PrivateKey,
        )

        self._private_key: Ed25519PrivateKey = serialization.load_pem_private_key(
            private_key_pem, password=None
        )

    @property
    def public_key_pem(self) -> bytes:
        from cryptography.hazmat.primitives import serialization

        return self._private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

    def sign(
        self,
        operation: str,
        payload: Any,
        operator: str,
        expires_in_seconds: float = 300.0,
        nonce: str | None = None,
    ) -> SignedApprovalEd25519:
        if not operator or not operator.strip():
            raise ValueError("Approver identity must not be empty")
        if nonce is None:
            nonce = hashlib.sha256(
                f"{time.time()}:{os.urandom(16).hex()}:{operator}".encode()
            ).hexdigest()
        if not nonce or not nonce.strip():
            raise ValueError("Approval nonce must not be empty")

        payload_bytes = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
        payload_hash = hashlib.sha256(payload_bytes).hexdigest()
        expires_at = time.time() + expires_in_seconds
        message = json.dumps({
            "operation": operation,
            "payload_hash": payload_hash,
            "operator": operator,
            "expires_at": expires_at,
            "nonce": nonce,
        }, sort_keys=True, default=str)
        signature = self._private_key.sign(message.encode("utf-8"))

        return SignedApprovalEd25519(
            operation=operation,
            payload_hash=payload_hash,
            operator=operator,
            expires_at=expires_at,
            nonce=nonce,
            signature=signature.hex(),
        )