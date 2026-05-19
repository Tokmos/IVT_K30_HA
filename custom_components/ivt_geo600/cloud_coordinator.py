from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .cloud_api import IVTCloudApi
from .const import (
    CLOUD_NUMERIC_SENSORS,
    CLOUD_TEMP_SENSORS,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class IVTCloudCoordinator(DataUpdateCoordinator[dict[str, float | str | None]]):
    def __init__(self, hass: HomeAssistant, api: IVTCloudApi) -> None:
        self.api = api
        self._lock = asyncio.Lock()
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_cloud",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )

    async def _async_update_data(self) -> dict[str, float | str | None]:
        async with self._lock:
            return await self._fetch_all()

    async def _fetch_all(self) -> dict[str, float | str | None]:
        data: dict[str, float | str | None] = {}

        for sensor_id, (_name, path) in CLOUD_TEMP_SENSORS.items():
            try:
                data[sensor_id] = await self.api.get_value(path)
            except Exception as err:
                _LOGGER.warning("Cloud fetch failed for %s: %s", sensor_id, err)
                data[sensor_id] = None

        for sensor_id, (_name, path, _unit) in CLOUD_NUMERIC_SENSORS.items():
            try:
                data[sensor_id] = await self.api.get_value(path)
            except Exception as err:
                _LOGGER.warning("Cloud fetch failed for %s: %s", sensor_id, err)
                data[sensor_id] = None

        if all(v is None for v in data.values()):
            raise UpdateFailed("All cloud endpoints returned None - check tokens or device ID")

        return data

    @property
    def all_sensor_keys(self) -> dict[str, tuple[str, str | None]]:
        result: dict[str, tuple[str, str | None]] = {}
        for k, (name, _path) in CLOUD_TEMP_SENSORS.items():
            result[k] = (name, "C")
        for k, (name, _path, unit) in CLOUD_NUMERIC_SENSORS.items():
            result[k] = (name, unit)
        return result
