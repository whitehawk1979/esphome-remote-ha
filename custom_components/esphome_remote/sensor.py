"""Sensor platform for ESPHome Remote Manager."""
import logging
from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .device import get_device_info

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Set up sensor entities from config entry."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    api = hass.data[DOMAIN][entry.entry_id]["api"]

    entities = []
    for device_name, device_data in coordinator.data.items():
        entities.append(ESPHomeStatusSensor(coordinator, entry, device_name, device_data))
        entities.append(ESPHomeVersionSensor(coordinator, entry, device_name, device_data, "deployed"))
        entities.append(ESPHomeVersionSensor(coordinator, entry, device_name, device_data, "latest"))

    async_add_entities(entities, True)

    # Dynamic entity addition when new devices appear
    @callback
    def _async_add_entities():
        """Add entities for new devices."""
        new_entities = []
        existing_unique_ids = {
            entity.unique_id
            for entity in hass.data[DOMAIN].get("_sensor_entities", [])
        }
        for device_name, device_data in coordinator.data.items():
            for suffix in ["status", "deployed_version", "latest_version"]:
                uid = f"esphome_remote_{device_name}_{suffix}"
                if uid not in existing_unique_ids:
                    if suffix == "status":
                        new_entities.append(ESPHomeStatusSensor(coordinator, entry, device_name, device_data))
                    else:
                        ver_type = "deployed" if suffix == "deployed_version" else "latest"
                        new_entities.append(ESPHomeVersionSensor(coordinator, entry, device_name, device_data, ver_type))
                    existing_unique_ids.add(uid)

        if new_entities:
            async_add_entities(new_entities, True)
            hass.data[DOMAIN]["_sensor_entities"] = hass.data[DOMAIN].get("_sensor_entities", []) + new_entities

    coordinator.async_add_listener(_async_add_entities)


class ESPHomeStatusSensor(CoordinatorEntity, SensorEntity):
    """Sensor for device status."""

    def __init__(self, coordinator, entry, device_name, device_data):
        super().__init__(coordinator)
        self._device_name = device_name
        self._attr_unique_id = f"esphome_remote_{device_name}_status"
        self._attr_name = f"{device_name} Status"
        self._attr_icon = "mdi:wifi"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_device_info = get_device_info(entry, device_name, device_data)

    @property
    def native_value(self):
        data = self.coordinator.data.get(self._device_name, {})
        return data.get("status", "unknown")

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data.get(self._device_name, {})
        return {
            "platform": data.get("platform", "unknown"),
            "board": data.get("board", "unknown"),
            "address": data.get("address", "unknown"),
            "integrations_count": len(data.get("integrations", [])),
            "update_available": data.get("update_available", False),
        }


class ESPHomeVersionSensor(CoordinatorEntity, SensorEntity):
    """Sensor for firmware version."""

    def __init__(self, coordinator, entry, device_name, device_data, version_type):
        super().__init__(coordinator)
        self._device_name = device_name
        self._version_type = version_type
        self._attr_unique_id = f"esphome_remote_{device_name}_{version_type}_version"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_device_info = get_device_info(entry, device_name, device_data)

        if version_type == "deployed":
            self._attr_name = f"{device_name} Firmware Version"
            self._attr_icon = "mdi:chip"
        else:
            self._attr_name = f"{device_name} Latest Version"
            self._attr_icon = "mdi:new-box"

    @property
    def native_value(self):
        data = self.coordinator.data.get(self._device_name, {})
        if self._version_type == "deployed":
            version = data.get("deployed_version", "")
        else:
            version = data.get("current_version", "")
        return version or "not installed"