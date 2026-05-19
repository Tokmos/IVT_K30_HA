from __future__ import annotations

import hashlib
import time
import urllib.parse
from base64 import urlsafe_b64encode
from typing import Any

import aiohttp

from .const import (
    CLOUD_CLIENT_ID,
    CLOUD_CODE_VERIFIER,
    CLOUD_REDIRECT_URI,
    CLOUD_SCOPES,
    POINTT_BASE_URL,
    SINGLEKEY_AUTH_URL,
    SINGLEKEY_TOKEN_URL,
)


class IVTAuthError(Exception):
    pass


class IVTCloudApi:
    def __init__(
        self,
        device_id: str,
        access_token: str,
        refresh_token: str | None = None,
        expires_at: float = 0,
        on_token_refresh=None,
    ) -> None:
        self.device_id = device_id
        self._access_token = access_token
        self._refresh_token = refresh_token
        self._expires_at = expires_at
        self._on_token_refresh = on_token_refresh

    @staticmethod
    def build_auth_url() -> str:
        verifier = CLOUD_CODE_VERIFIER.encode()
        challenge = urlsafe_b64encode(
            hashlib.sha256(verifier).digest()
        ).rstrip(b"=").decode()
        params = {
            "client_id": CLOUD_CLIENT_ID,
            "response_type": "code",
            "redirect_uri": CLOUD_REDIRECT_URI,
            "scope": CLOUD_SCOPES,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "login",
            "style_id": "tt_bsch",
        }
        return f"{SINGLEKEY_AUTH_URL}?{urllib.parse.urlencode(params)}"

    @staticmethod
    def extract_code(callback_url: str) -> str:
        parsed = urllib.parse.urlparse(callback_url)
        qs = urllib.parse.parse_qs(parsed.query)
        codes = qs.get("code")
        if not codes:
            raise IVTAuthError(f"No 'code' parameter found in URL: {callback_url}")
        return codes[0]

    @classmethod
    async def exchange_code(cls, code: str, device_id: str) -> "IVTCloudApi":
        async with aiohttp.ClientSession() as session:
            resp = await session.post(
                SINGLEKEY_TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": CLOUD_REDIRECT_URI,
                    "client_id": CLOUD_CLIENT_ID,
                    "code_verifier": CLOUD_CODE_VERIFIER,
                },
                timeout=aiohttp.ClientTimeout(total=20),
            )
            if resp.status != 200:
                text = await resp.text()
                raise IVTAuthError(f"Token exchange failed ({resp.status}): {text}")
            data = await resp.json()
        return cls(
            device_id=device_id,
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=time.time() + data.get("expires_in", 3600) - 60,
        )

    async def _refresh(self) -> None:
        if not self._refresh_token:
            raise IVTAuthError("No refresh token available - re-authenticate")
        async with aiohttp.ClientSession() as session:
            resp = await session.post(
                SINGLEKEY_TOKEN_URL,
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self._refresh_token,
                    "client_id": CLOUD_CLIENT_ID,
                },
                timeout=aiohttp.ClientTimeout(total=20),
            )
            if resp.status != 200:
                text = await resp.text()
                raise IVTAuthError(f"Token refresh failed ({resp.status}): {text}")
            data = await resp.json()
        self._access_token = data["access_token"]
        self._refresh_token = data.get("refresh_token", self._refresh_token)
        self._expires_at = time.time() + data.get("expires_in", 3600) - 60
        if self._on_token_refresh:
            self._on_token_refresh(
                self._access_token, self._refresh_token, self._expires_at
            )

    def _is_expired(self) -> bool:
        return time.time() >= self._expires_at

    def token_snapshot(self) -> dict:
        return {
            "access_token": self._access_token,
            "refresh_token": self._refresh_token,
            "expires_at": self._expires_at,
        }

    def _resource_url(self, path: str) -> str:
        return f"{POINTT_BASE_URL}{self.device_id}/resource{path}"

    async def get(self, path: str) -> Any | None:
        if self._is_expired():
            await self._refresh()
        url = self._resource_url(path)
        async with aiohttp.ClientSession() as session:
            resp = await session.get(
                url,
                headers={"Authorization": f"Bearer {self._access_token}"},
                timeout=aiohttp.ClientTimeout(total=30),
            )
            if resp.status == 404:
                return None
            if resp.status == 401:
                await self._refresh()
                return await self.get(path)
            if resp.status != 200:
                return None
            return await resp.json()

    async def get_value(self, path: str) -> float | str | None:
        data = await self.get(path)
        if data is None:
            return None
        return data.get("value")

    async def test_connection(self) -> bool:
        result = await self.get("/system/sensors/temperatures/outdoor_t1")
        return result is not None
