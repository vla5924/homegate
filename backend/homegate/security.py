from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from pydantic import BaseModel, Field

from .storage import atomic_write_json


SESSION_COOKIE_NAME = "homegate_session"
CSRF_COOKIE_NAME = "homegate_csrf"
SESSION_TTL_SECONDS = 12 * 60 * 60


class LoginRequest(BaseModel):
    password: str = Field(min_length=1, max_length=256)


@dataclass(frozen=True)
class SessionCookies:
    session_token: str
    csrf_token: str


class SessionService:

    def __init__(
        self,
        session_secret: bytes,
        access_password: str | None = None,
        clock: Callable[[], float] = time.time,
        session_ttl_seconds: int = SESSION_TTL_SECONDS,
    ) -> None:
        if len(session_secret) < 32:
            raise ValueError("Session secret must contain at least 32 bytes")
        self._session_secret = session_secret
        self._access_password = access_password
        self._clock = clock
        self._session_ttl_seconds = session_ttl_seconds

    @property
    def authentication_enabled(self) -> bool:
        return self._access_password is not None

    def issue_csrf_token(self) -> str:
        return secrets.token_urlsafe(32)

    def login(self, password: str) -> SessionCookies | None:
        if self._access_password is None:
            return None
        if not secrets.compare_digest(password.encode(), self._access_password.encode()):
            return None
        csrf_token = secrets.token_urlsafe(32)
        issued_at = self._clock()
        payload = {
            "csrf": csrf_token,
            "expires": issued_at + self._session_ttl_seconds,
            "issued": issued_at,
            "subject": "homegate",
        }
        return SessionCookies(self._sign(payload), csrf_token)

    def validate_session(self, session_token: str | None) -> str | None:
        if not session_token:
            return None
        encoded_payload, separator, signature = session_token.partition(".")
        if not separator or not signature:
            return None
        try:
            padded_payload = encoded_payload + "=" * (-len(encoded_payload) % 4)
            payload = json.loads(base64.urlsafe_b64decode(padded_payload.encode()))
            expected_signature = self._signature(encoded_payload)
            if not hmac.compare_digest(signature, expected_signature):
                return None
            if not isinstance(payload, dict) or payload.get("subject") != "homegate":
                return None
            if not isinstance(payload.get("expires"), (int, float)) or payload["expires"] <= self._clock():
                return None
            csrf_token = payload.get("csrf")
            if not isinstance(csrf_token, str) or not csrf_token:
                return None
            return csrf_token
        except (KeyError, TypeError, ValueError):
            return None

    def _sign(self, payload: dict[str, object]) -> str:
        encoded_payload = base64.urlsafe_b64encode(
            json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
        ).decode().rstrip("=")
        return f"{encoded_payload}.{self._signature(encoded_payload)}"

    def _signature(self, encoded_payload: str) -> str:
        digest = hmac.new(
            self._session_secret,
            encoded_payload.encode(),
            hashlib.sha256,
        ).digest()
        return base64.urlsafe_b64encode(digest).decode().rstrip("=")


class SessionSecretStore:

    def __init__(self, path: Path) -> None:
        self.path = path

    def load_or_create(self) -> bytes:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            secret = bytes.fromhex(payload["secret"])
            if len(secret) >= 32:
                return secret
        except FileNotFoundError:
            pass
        except (KeyError, TypeError, ValueError):
            pass
        secret = secrets.token_bytes(32)
        atomic_write_json(self.path, {"secret": secret.hex()})
        return secret
