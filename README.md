# ESPHome Remote Manager - Home Assistant Integration

Custom integration for [ESPHome Remote Manager](http://192.168.1.64:8080) that provides:

- **Update entities** – Firmware OTA updates with one-click install
- **Sensor entities** – Device status, firmware version, latest version  
- **Button entities** – Compile firmware on demand
- **Sidebar panel** – Full management UI embedded in HA

## Installation via HACS

1. Go to **HACS** → **Integrations** → **Explore & Download**
2. Search for "ESPHome Remote Manager"
3. Click **Download**
4. Restart Home Assistant
5. Go to **Settings** → **Devices & Services** → **Add Integration**
6. Search for "ESPHome Remote Manager"
7. Enter your Manager URL (e.g., `http://192.168.1.64:8080`)

## Manual Installation

1. Download the [latest release](https://github.com/whitehawk1979/esphome-remote-ha/releases)
2. Extract to `/config/custom_components/esphome_remote/`
3. Restart Home Assistant
4. Add the integration via Settings → Devices & Services

## Configuration

| Option | Default | Description |
|--------|---------|-------------|
| Host | `http://192.168.1.64:8080` | ESPHome Remote Manager URL |
| Scan interval | 30 | Polling interval in seconds |

## Entities per device

| Type | Entity | Description |
|------|--------|-------------|
| Update | `update.esphome_DEVICE_firmware` | Firmware update with install button |
| Sensor | `sensor.esphome_DEVICE_status` | Device status (online/offline) |
| Sensor | `sensor.esphome_DEVICE_firmware_version` | Installed firmware version |
| Sensor | `sensor.esphome_DEVICE_latest_version` | Latest available version |
| Button | `button.esphome_DEVICE_compile` | Trigger firmware compilation |

## Sidebar Panel

After configuration, a sidebar entry "ESPHome Manager" appears, embedding the full Manager UI.

## Requirements

- Home Assistant 2024.1.0+
- ESPHome Remote Manager running on your network
- Network access from HA to the Manager
