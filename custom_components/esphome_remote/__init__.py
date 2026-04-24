"""ESPHome Remote Manager - Home Assistant Integration.

Provides:
- Config flow (setup wizard)
- DataUpdateCoordinator (polls Manager API)
- Sensor entities (status, versions)
- Update entities (firmware OTA updates)
- Button entities (compile)
- Sidebar panel (iframe to Manager UI)
"""
import asyncio
import logging
import os
from datetime import timedelta
from pathlib import Path

import aiohttp
import async_timeout
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_SCAN_INTERVAL, CONF_URL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .const import DOMAIN, DEFAULT_HOST, DEFAULT_SCAN_INTERVAL, PANEL_NAME

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "update", "button"]


async def async_setup(hass: HomeAssistant, config: dict):
    """Set up the ESPHome Remote component."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Set up ESPHome Remote from a config entry."""
    host = entry.data[CONF_HOST]
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

    session = async_get_clientsession(hass)
    api = ESPHomeRemoteAPI(host, session)

    coordinator = ESPHomeRemoteCoordinator(
        hass,
        api=api,
        scan_interval=scan_interval,
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "api": api,
        "host": host,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register sidebar panel (panel_iframe)
    _register_panel(hass, host)

    return True


def _register_panel(hass: HomeAssistant, host: str):
    """Register the ESPHome Manager sidebar panel."""
    # Use panel_iframe for a stable sidebar integration
    panel_config = {
        "title": "ESPHome Manager",
        "url_path": PANEL_NAME,
        "icon": "mdi:chip",
        "url": host,
        "require_admin": False,
    }

    # Check if panel already registered
    try:
        hass.components.frontend.async_remove_panel(PANEL_NAME)
    except Exception:
        pass

    hass.components.frontend.async_register_panel(
        component="iframe",
        sidebar_title="ESPHome Manager",
       sidebar_icon="mdi:chip",
        url_path=PANEL_NAME,
        config=panel_config,
        require_admin=False,
    )

    _LOGGER.info("ESPHome Manager panel registered at /%s-panel", PANEL_NAME)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)

    # Remove panel
    try:
        hass.components.frontend.async_remove_panel(PANEL_NAME)
    except Exception:
        pass

    return unload_ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry):
    """Remove config entry."""
    try:
        hass.components.frontend.async_remove_panel(PANEL_NAME)
    except Exception:
        pass


class ESPHomeRemoteAPI:
    """ESPHome Remote Manager API client."""

    def __init__(self, host: str, session: aiohttp.ClientSession):
        self.host = host.rstrip("/")
        self.session = session

    async def async_get_devices(self) -> list[dict]:
        """Get all devices."""
        try:
            async with async_timeout.timeout(10):
                resp = await self.session.get(f"{self.host}/api/devices")
                resp.raise_for_status()
                data = await resp.json()
                if data.get("success"):
                    return data.get("devices", [])
                raise UpdateFailed(f"API error: {data}")
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise UpdateFailed(f"Error fetching devices: {err}") from err

    async def async_get_device(self, name: str) -> dict:
        """Get single device details."""
        try:
            async with async_timeout.timeout(10):
                resp = await self.session.get(f"{self.host}/api/device/{name}")
                resp.raise_for_status()
                return await resp.json()
        except aiohttp.ClientError as err:
            _LOGGER.error("Error fetching device %s: %s", name, err)
            return {}

    async def async_update_device(self, name: str) -> dict:
        """Trigger firmware update (compile + OTA)."""
        try:
            async with async_timeout.timeout(30):
                resp = await self.session.post(
                    f"{self.host}/api/update/{name}/async",
                )
                resp.raise_for_status()
                return await resp.json()
        except aiohttp.ClientError as err:
            _LOGGER.error("Error updating device %s: %s", name, err)
            return {"success": False, "error": str(err)}

    async def async_compile_device(self, name: str) -> dict:
        """Trigger compile."""
        try:
            async with async_timeout.timeout(30):
                resp = await self.session.post(
                    f"{self.host}/api/compile/{name}/async",
                )
                resp.raise_for_status()
                return await resp.json()
        except aiohttp.ClientError as err:
            _LOGGER.error("Error compiling device %s: %s", name, err)
            return {"success": False, "error": str(err)}

    async def async_get_task(self, task_id: str) -> dict:
        """Get task status."""
        try:
            async with async_timeout.timeout(10):
                resp = await self.session.get(f"{self.host}/api/task/{task_id}")
                resp.raise_for_status()
                return await resp.json()
        except aiohttp.ClientError as err:
            _LOGGER.error("Error fetching task %s: %s", task_id, err)
            return {}

    async def async_get_health(self) -> dict:
        """Get health status."""
        try:
            async with async_timeout.timeout(10):
                resp = await self.session.get(f"{self.host}/api/health")
                resp.raise_for_status()
                return await resp.json()
        except aiohttp.ClientError as err:
            _LOGGER.error("Error fetching health: %s", err)
            return {}


class ESPHomeRemoteCoordinator(DataUpdateCoordinator):
    """Coordinator to poll ESPHome Remote Manager."""

    def __init__(self, hass, api, scan_interval):
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api

    async def _async_update_data(self):
        """Fetch data from API."""
        devices = await self.api.async_get_devices()
        device_map = {}
        for device in devices:
            name = device.get("name", "unknown")
            device_map[name] = {
                "name": name,
                "platform": device.get("platform"),
                "board": device.get("board"),
                "deployed_version": device.get("deployed_version", ""),
                "current_version": device.get("current_version", ""),
                "update_available": device.get("update_available", False),
                "status": device.get("status", "unknown"),
                "address": device.get("address"),
                "integrations": device.get("integrations", []),
                "configuration": device.get("configuration", ""),
            }
        return device_map