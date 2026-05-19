from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PASSWORD, CONF_PORT

from .cloud_api import IVTAuthError, IVTCloudApi
from .const import (
    CONF_ACCESS_TOKEN,
    CONF_CONNECTION_TYPE,
    CONF_DEVICE_ID,
    CONF_REFRESH_TOKEN,
    CONF_TOKEN_EXPIRES_AT,
    CONN_CLOUD,
    CONN_LOCAL,
    DEFAULT_PORT,
    DOMAIN,
)
from .coordinator import IVTCoordinator

_LOCAL_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
        vol.Required("token"): str,
        vol.Required(CONF_PASSWORD): str,
    }
)

_CLOUD_DEVICE_SCHEMA = vol.Schema({vol.Required(CONF_DEVICE_ID): str})

_CLOUD_MANUAL_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_DEVICE_ID): str,
        vol.Required(CONF_ACCESS_TOKEN): str,
        vol.Optional(CONF_REFRESH_TOKEN, default=""): str,
    }
)


class IVTConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._device_id: str = ""
        self._auth_url: str = ""

    async def async_step_user(self, user_input=None):
        return self.async_show_menu(
            step_id="user",
            menu_options={"local": "Local HTTP (IP-module)", "cloud": "Bosch Cloud (K30 RF)"},
        )

    # ── Local ─────────────────────────────────────────────────────────────────

    async def async_step_local(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input["token"].replace("-", "")
            data = {**user_input, "token": token, CONF_CONNECTION_TYPE: CONN_LOCAL}
            coordinator = IVTCoordinator(
                self.hass,
                host=data[CONF_HOST],
                port=data[CONF_PORT],
                token=token,
                password=data[CONF_PASSWORD],
            )
            try:
                await coordinator.async_discover()
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=f"IVT Geo 600 - Local ({data[CONF_HOST]})", data=data
                )
        return self.async_show_form(
            step_id="local", data_schema=_LOCAL_SCHEMA, errors=errors
        )

    # ── Cloud: choose auth method ─────────────────────────────────────────────

    async def async_step_cloud(self, user_input=None):
        return self.async_show_menu(
            step_id="cloud",
            menu_options={
                "cloud_oauth": "Log in with Bosch SingleKey ID (browser)",
                "cloud_manual": "Paste tokens manually",
            },
        )

    # ── Cloud OAuth: step A — enter device ID ────────────────────────────────

    async def async_step_cloud_oauth(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            self._device_id = user_input[CONF_DEVICE_ID].strip()
            self._auth_url = IVTCloudApi.build_auth_url()
            return await self.async_step_cloud_oauth_callback()
        return self.async_show_form(
            step_id="cloud_oauth",
            data_schema=_CLOUD_DEVICE_SCHEMA,
            errors=errors,
        )

    # ── Cloud OAuth: step B — show auth URL, collect callback URL ────────────
    #
    # The auth URL is injected as a pre-filled field so it is always visible
    # in the HA UI regardless of whether strings.json is loaded.
    # The user copies it, logs in, copies the redirect URL and pastes it back.

    async def async_step_cloud_oauth_callback(self, user_input=None):
        errors: dict[str, str] = {}

        schema = vol.Schema(
            {
                vol.Optional(
                    "step1_open_this_url_in_browser",
                    default=self._auth_url,
                ): str,
                vol.Required("callback_url"): str,
            }
        )

        if user_input is not None:
            # Ignore the display-only auth URL field; only use callback_url
            try:
                code = IVTCloudApi.extract_code(user_input["callback_url"])
                api = await IVTCloudApi.exchange_code(code, self._device_id)
            except IVTAuthError:
                errors["base"] = "invalid_auth"
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                snap = api.token_snapshot()
                await self.async_set_unique_id(self._device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"IVT Geo 600 - Cloud ({self._device_id})",
                    data={
                        CONF_CONNECTION_TYPE: CONN_CLOUD,
                        CONF_DEVICE_ID: self._device_id,
                        CONF_ACCESS_TOKEN: snap["access_token"],
                        CONF_REFRESH_TOKEN: snap["refresh_token"],
                        CONF_TOKEN_EXPIRES_AT: snap["expires_at"],
                    },
                )

        return self.async_show_form(
            step_id="cloud_oauth_callback",
            data_schema=schema,
            errors=errors,
        )

    # ── Cloud manual ──────────────────────────────────────────────────────────

    async def async_step_cloud_manual(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID].strip()
            api = IVTCloudApi(
                device_id=device_id,
                access_token=user_input[CONF_ACCESS_TOKEN],
                refresh_token=user_input.get(CONF_REFRESH_TOKEN) or None,
                expires_at=0,
            )
            try:
                ok = await api.test_connection()
                if not ok:
                    errors["base"] = "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"
            if not errors:
                snap = api.token_snapshot()
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"IVT Geo 600 - Cloud ({device_id})",
                    data={
                        CONF_CONNECTION_TYPE: CONN_CLOUD,
                        CONF_DEVICE_ID: device_id,
                        CONF_ACCESS_TOKEN: snap["access_token"],
                        CONF_REFRESH_TOKEN: snap["refresh_token"],
                        CONF_TOKEN_EXPIRES_AT: snap["expires_at"],
                    },
                )
        return self.async_show_form(
            step_id="cloud_manual",
            data_schema=_CLOUD_MANUAL_SCHEMA,
            errors=errors,
        )
