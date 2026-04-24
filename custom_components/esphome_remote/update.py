"""Update platform for ESPHome Remote Manager.

Provides firmware update entities that appear in HA's Settings → Updates.
Clicking "Install" triggers compile + OTA via the Manager API.
"""
import asyncio
import logging
from homeassistant.components.update import UpdateEntity, UpdateDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .device import get_device_info

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Set up update entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    api = hass.data[DOMAIN][entry.entry_id]["api"]

    entities = []
    for device_name, device_data in coordinator.data.items():
        if device_data.get("platform"):
            entities.append(ESPHomeFirmwareUpdate(coordinator, entry, device_name, device_data, api))

    async_add_entities(entities, True)


class ESPHomeFirmwareUpdate(CoordinatorEntity, UpdateEntity):
    """Update entity for ESPHome device firmware."""

    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_supported_features = 1  # INSTALL

    def __init__(self, coordinator, entry, device_name, device_data, api):
        super().__init__(coordinator)
        self._device_name = device_name
        self._api = api
        self._attr_unique_id = f"esphome_remote_{device_name}_firmware"
        self._attr_name = f"{device_name} Firmware"
        self._attr_icon = "mdi:chip-upgrade"
        self._attr_device_info = get_device_info(entry, device_name, device_data)
        self._installing = False

    @property
    def installed_version(self):
        data = self.coordinator.data.get(self._device_name, {})
        version = data.get("deployed_version", "")
        return version or None

    @property
    def latest_version(self):
        data = self.coordinator.data.get(self._device_name, {})
        version = data.get("current_versions", "")
        return version or None

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data.get(self._device_name, {})
        return {
            "platform": data.get("platform", "unknown"),
            "board": data.get("board", "unknown"),
            "address": data.get("address", "unknown"),
            "update_available": data.get("update_available", False),
            "integrations": ", ".join(data.get("integrations", [])[:10]),
        }

    async def async_install(self, version=None, backup=False):
        """Install an update (compile + OTA)."""
        _LOGGER.info("Starting firmware update for %s", self._device_name)
        self._installing = True
        self.async_write_ha_state()

        try:
            result = await self._api.async_update_device(self._device_name)
            if result.get("success"):
                task_id = result.get("task_id")
                _LOGGER.info("Update task started for %s: %s", self._device_name, task_id)
                if task_id:
                    for _ in range(60):  # Max 5 min wait
                        await asyncio.sleep(5)
                        task = await self._api.async_get_task(task_id)
                        status = task.get("status", "")
                        if status in ("uploaded", "completed", "success"):
                            _LOGGER.info("Update completed for %s", self._device_name)
                            break
                        if status in ("error", "failed"):
                            _LOGGER.error("Update failed for %s: %s", self._device_name, task)
                            break
            else:
                _LOGGER.error("Failed to start update for %s: %s", self._device_name, result)
        finally:
            self._installing = False
            await self.coordinator.async_request_refresh()

    @property
    def in_progress(self):
        return self._installing