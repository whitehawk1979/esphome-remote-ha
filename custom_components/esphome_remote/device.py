"""Device registry helpers for ESPHome Remote Manager."""
from homeassistant.helpers.entity import DeviceInfo
from .const import DOMAIN


def get_device_info(entry, device_name, device_data):
    """Create DeviceInfo for a device."""
    identifiers = {(DOMAIN, device_name)}
    # Also add the configuration slug as identifier
    config = device_data.get("configuration", "")
    if config:
        identifiers.add((DOMAIN, config))

    return DeviceInfo(
        identifiers=identifiers,
        name=f"ESPHome {device_name}",
        manufacturer="ESPHome",
        model=device_data.get("board", device_data.get("platform", "unknown")),
        sw_version=device_data.get("deployed_version", "unknown"),
        hw_version=device_data.get("platform", "unknown"),
        configuration_url=device_data.get("address", ""),
    )