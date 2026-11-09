from __future__ import annotations

import json
import logging
import os
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlencode

import httpx


logger = logging.getLogger(__name__)
AUTHORIZATION_ENDPOINT = "https://oauth.yandex.ru/authorize"
TOKEN_ENDPOINT = "https://oauth.yandex.ru/token"
STATE_TTL_SECONDS = 600


class OAuthTokenStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> str | None:
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            token = payload["token"]
            if not isinstance(token, str) or not token:
                return None
            return token
        except FileNotFoundError:
            return None
        except (OSError, KeyError, TypeError, ValueError):
            return None

    def save(self, token: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(f"{self.path.suffix}.tmp")
        temporary_path.write_text(json.dumps({"token": token}), encoding="utf-8")
        os.chmod(temporary_path, 0o600)
        os.replace(temporary_path, self.path)

    def delete(self) -> None:
        try:
            self.path.unlink()
        except FileNotFoundError:
            return


@dataclass
class _PendingState:
    value: str
    expires_at: float


class YandexOAuthService:
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        token_store: OAuthTokenStore,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.client_id = client_id.strip()
        self.client_secret = client_secret.strip()
        self.redirect_uri = redirect_uri.strip()
        self.token_store = token_store
        self.configured = bool(self.client_id and self.client_secret and self.redirect_uri)
        self._client = httpx.AsyncClient(transport=transport, timeout=httpx.Timeout(10.0))
        self._pending_states: list[_PendingState] = []

    @property
    def connected(self) -> bool:
        return self.token_store.load() is not None

    def begin(self) -> str | None:
        if not self.configured:
            return None
        self._remove_expired_states()
        state = secrets.token_urlsafe(32)
        self._pending_states.append(_PendingState(state, time.time() + STATE_TTL_SECONDS))
        query = urlencode(
            {
                "response_type": "code",
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "state": state,
            }
        )
        return f"{AUTHORIZATION_ENDPOINT}?{query}"

    async def complete(self, code: str, state: str) -> bool:
        if not self.configured:
            return False
        if not self._consume_state(state):
            return False
        try:
            response = await self._client.post(
                TOKEN_ENDPOINT,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
            )
            response.raise_for_status()
            token = response.json()["access_token"]
        except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
            logger.warning("Yandex OAuth token exchange failed: %s", error)
            return False

        self.token_store.save(token)
        return True

    async def aclose(self) -> None:
        await self._client.aclose()

    def _consume_state(self, value: str) -> bool:
        self._remove_expired_states()
        now = time.time()
        for pending in self._pending_states:
            if secrets.compare_digest(pending.value, value):
                self._pending_states = [
                    item for item in self._pending_states if item is not pending and item.expires_at > now
                ]
                return True
        return False

    def _remove_expired_states(self) -> None:
        now = time.time()
        self._pending_states = [item for item in self._pending_states if item.expires_at > now]
