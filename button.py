"""Button platform for ESPHome Remote Manager."""
import logging
from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .device import get_device_info

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Set up button entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    api = hass.data[DOMAIN][entry.entry_id]["api"]

    entities = []
    for device_name, device_data in coordinator.data.items():
        if device_data.get("platform"):
            entities.append(ESPHomeCompileButton(coordinator, entry, device_name, device_data, api))

    async_add_entities(entities, True)


class ESPHomeCompileButton(CoordinatorEntity, ButtonEntity):
    """Button to compile firmware for a device."""

    def __init__(self, coordinator, entry, device_name, device_data, api):
        super().__init__(coordinator)
        self._device_name = device_name
        self._api = api
        self._attr_unique_id = f"esphome_remote_{device_name}_compile"
        self._attr_name = f"{device_name} Compile"
        self._attr_icon = "mdi:hammer-wrench"
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_device_info = get_device_info(entry, device_name, device_data)

    async def async_press(self):
        """Handle button press."""
        _LOGGER.info("Compiling firmware for %s", self._device_name)
        result = await self._api.async_compile_device(self._device_name)
        if result.get("success"):
            _LOGGER.info("Compile started for %s: %s", self._device_name, result)
        else:
            _LOGGER.error("Failed to compile %s: %s", self._device_name, result)