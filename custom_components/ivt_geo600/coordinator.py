from __future__ import annotations

import base64
import hashlib
import json
import logging
from datetime import timedelta

import aiohttp
from Crypto.Cipher import AES

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, MAGIC_IVT, TEMPERATURE_ENDPOINTS

_LOGGER = logging.getLogger(__name__)

_HEADERS = {"User-Agent": "TeleHeater", "Connection": "keep-alive"}


def _derive_key(token: str, password: str) -> bytes:
    t = token.encode()
    p = password.encode()
    h1 = hashlib.md5(t + MAGIC_IVT).hexdigest()
    h2 = hashlib.md5(MAGIC_IVT + p).hexdigest()
    return bytes.fromhex(h1 + h2)


def _decrypt(raw: bytes, key: bytes) -> dict:
    data = base64.b64decode(raw)
    remainder = len(data) % 16
    if remainder:
        data += b"\x00" * (16 - remainder)
    cipher = AES.new(key, AES.MODE_ECB)
    plaintext = cipher.decrypt(data).rstrip(b"\x00").decode()
    return json.loads(plaintext)


class IVTCoordinator(DataUpdateCoordinator[dict[str, float | None]]):
    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        port: int,
        token: str,
        password: str,
    ) -> None:
        self._base_url = f"http://{host}:{port}"
        self._key = _derive_key(token, password)
        self._active: dict[str, str] = {}
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )

    async def async_discover(self) -> None:
        async with aiohttp.ClientSession(headers=_HEADERS) as session:
            for key, (_name, path) in TEMPERATURE_ENDPOINTS.items():
                try:
                    value = await self._get(session, path)
                    if value is not None:
                        self._active[key] = path
                        _LOGGER.debug("Discovered sensor %s = %s C", key, value)
                except Exception as err:
                    _LOGGER.debug("Endpoint %s not available: %s", path, err)

        if not self._active:
            raise UpdateFailed("No temperature endpoints responded on the device")

    async def _get(self, session: aiohttp.ClientSession, path: str) -> float | None:
        url = f"{self._base_url}{path}"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status != 200:
                return None
            payload = _decrypt(await resp.read(), self._key)
            return payload.get("value")

    @property
    def active_sensors(self) -> dict[str, str]:
        return {k: TEMPERATURE_ENDPOINTS[k][0] for k in self._active}

    async def _async_update_data(self) -> dict[str, float | None]:
        results: dict[str, float | None] = {}
        async with aiohttp.ClientSession(headers=_HEADERS) as session:
            for key, path in self._active.items():
                try:
                    results[key] = await self._get(session, path)
                except Exception as err:
                    _LOGGER.warning("Failed to read %s: %s", key, err)
                    results[key] = None
        return results
