from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT, Platform
from homeassistant.core import HomeAssistant

from .cloud_api import IVTCloudApi
from .cloud_coordinator import IVTCloudCoordinator
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_CONNECTION_TYPE,
    CONF_DEVICE_ID,
    CONF_REFRESH_TOKEN,
    CONF_TOKEN_EXPIRES_AT,
    CONN_CLOUD,
    DOMAIN,
)
from .coordinator import IVTCoordinator

PLATFORMS = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if entry.data.get(CONF_CONNECTION_TYPE) == CONN_CLOUD:
        coordinator = _build_cloud_coordinator(hass, entry)
        await coordinator.async_config_entry_first_refresh()
    else:
        coordinator = IVTCoordinator(
            hass,
            host=entry.data[CONF_HOST],
            port=entry.data[CONF_PORT],
            token=entry.data["token"],
            password=entry.data[CONF_PASSWORD],
        )
        await coordinator.async_discover()
        await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return ok


def _build_cloud_coordinator(hass: HomeAssistant, entry: ConfigEntry) -> IVTCloudCoordinator:
    def _on_token_refresh(access_token: str, refresh_token: str, expires_at: float) -> None:
        hass.config_entries.async_update_entry(
            entry,
            data={
                **entry.data,
                CONF_ACCESS_TOKEN: access_token,
                CONF_REFRESH_TOKEN: refresh_token,
                CONF_TOKEN_EXPIRES_AT: expires_at,
            },
        )

    api = IVTCloudApi(
        device_id=entry.data[CONF_DEVICE_ID],
        access_token=entry.data[CONF_ACCESS_TOKEN],
        refresh_token=entry.data.get(CONF_REFRESH_TOKEN),
        expires_at=entry.data.get(CONF_TOKEN_EXPIRES_AT, 0),
        on_token_refresh=_on_token_refresh,
    )
    return IVTCloudCoordinator(hass, api)
