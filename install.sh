#!/bin/bash
# ESPHome Remote Manager - HA Integration Installer
# This script installs the custom component into Home Assistant
#
# Usage:
#   1. Samba/SSH: Copy this script to HA config and run
#   2. HassOS: Use the Terminal add-on
#   3. Manual: Download zip from Manager UI and extract to /config/custom_components/
#
# Requirements: HA with Samba share, SSH add-on, or Terminal add-on

set -e

MANAGER_URL="http://192.168.1.64:8080"
COMPONENT_NAME="esphome_remote"
HA_CONFIG="${HA_CONFIG_PATH:-/config}"
INSTALL_DIR="${HA_CONFIG}/custom_components/${COMPONENT_NAME}"

echo "🔧 ESPHome Remote Manager - HA Integration Installer"
echo "======================================================"
echo ""

# Check if Manager is reachable
echo "📡 Checking Manager connection..."
if curl -sf "${MANAGER_URL}/api/health" > /dev/null 2>&1; then
    HEALTH=$(curl -sf "${MANAGER_URL}/api/health")
    VERSION=$(echo "$HEALTH" | python3 -c "import sys,json; print(json.load(sys.stdin).get('esphome_version','?'))" 2>/dev/null || echo "?")
    echo "✅ Manager is healthy (ESPHome v${VERSION})"
else
    echo "❌ Cannot reach Manager at ${MANAGER_URL}"
    echo "   Make sure the ESPHome Remote Manager is running."
    exit 1
fi

# Create install directory
echo "📁 Creating ${INSTALL_DIR}..."
mkdir -p "${INSTALL_DIR}"

# Download files from Manager
echo "⬇️  Downloading integration files..."

FILES=(
    "__init__.py"
    "button.py"
    "config_flow.py"
    "const.py"
    "device.py"
    "manifest.json"
    "sensor.py"
    "strings.json"
    "update.py"
)

for FILE in "${FILES[@]}"; do
    echo "   - ${FILE}"
    # Files are served from the Manager's static endpoint
    curl -sf "${MANAGER_URL}/api/ha/integration/${FILE}" -o "${INSTALL_DIR}/${FILE}" 2>/dev/null || \
    curl -sf "https://raw.githubusercontent.com/morzsa/esphome-remote-ha/main/custom_components/${COMPONENT_NAME}/${FILE}" -o "${INSTALL_DIR}/${FILE}"
done

# Create translations directory
mkdir -p "${INSTALL_DIR}/translations"
curl -sf "${MANAGER_URL}/api/ha/integration/translations/hu.json" -o "${INSTALL_DIR}/translations/hu.json" 2>/dev/null || \
curl -sf "https://raw.githubusercontent.com/morzsa/esphome-remote-ha/main/custom_components/${COMPONENT_NAME}/translations/hu.json" -o "${INSTALL_DIR}/translations/hu.json"

echo ""
echo "✅ Integration files installed!"
echo ""
echo "📋 Next steps:"
echo "   1. Restart Home Assistant"
echo "   2. Go to Settings → Devices & Services → Add Integration"
echo "   3. Search for 'ESPHome Remote Manager'"
echo "   4. Enter the Manager URL: ${MANAGER_URL}"
echo "   5. The sidebar panel will appear automatically!"
echo ""
echo "🔄 To restart HA now, run:"
echo "   ha core restart"
echo ""

# Verify installation
echo "🔍 Verifying installation..."
if [ -f "${INSTALL_DIR}/manifest.json" ]; then
    echo "✅ manifest.json found"
else
    echo "⚠️  manifest.json not found - installation may be incomplete"
fi

echo ""
echo "🎉 Done! ESPHome Remote Manager integration is ready."