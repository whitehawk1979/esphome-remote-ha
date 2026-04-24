"""Config flow for ESPHome Remote Manager."""
import logging
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN, DEFAULT_HOST, DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class ESPHomeRemoteFlowHandler(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for ESPHome Remote Manager."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            host = user_input[CONF_HOST].rstrip("/")
            scan_interval = user_input.get("scan_interval", DEFAULT_SCAN_INTERVAL)

            try:
                import aiohttp
                import async_timeout
                session = async_get_clientsession(self.hass)
                async with async_timeout.timeout(10):
                    resp = await session.get(f"{host}/api/health")
                    if resp.status == 200:
                        data = await resp.json()
                        if data.get("status") == "healthy":
                            await self.async_set_unique_id(host)
                            self._abort_if_unique_id_configured()
                            return self.async_create_entry(
                                title=f"ESPHome Manager ({data.get('esphome_version', host)})",
                                data={
                                    CONF_HOST: host,
                                    "scan_interval": scan_interval,
                                },
                            )
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                vol.Optional("scan_interval", default=DEFAULT_SCAN_INTERVAL): int,
            }),
            errors=errors,
        )