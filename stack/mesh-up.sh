#!/bin/bash
# El Faro - mesh bring-up (BATMAN-adv over IBSS)
# Parametrized: auto-detects the AR9271 dongle instead of a hardcoded MAC,
# so it works on any new laptop without editing interface names.
#
# Usage:  ./mesh-up.sh <mesh_ip>
#   e.g.  ./mesh-up.sh 192.168.199.2/24   (node #2)
#         ./mesh-up.sh 192.168.199.1/24   (node #1)
#
# If auto-detect picks the wrong interface, set IFACE by hand below.

set -e

MESH_IP="${1:-192.168.199.2/24}"

# --- Auto-detect the AR9271 (ath9k_htc) interface -----------------------------
# The AR9271 USB dongle is the one that supports IBSS. Find the wlan interface
# whose driver is ath9k_htc. Falls back to the first wlx* interface if needed.
IFACE=""
for dev in /sys/class/net/wl*; do
    [ -e "$dev" ] || continue
    name=$(basename "$dev")
    drv=$(basename "$(readlink -f "$dev/device/driver" 2>/dev/null)" 2>/dev/null)
    if [ "$drv" = "ath9k_htc" ]; then
        IFACE="$name"
        break
    fi
done
# Fallback: first USB wlan interface (wlx*)
if [ -z "$IFACE" ]; then
    IFACE=$(ls /sys/class/net/ | grep -E '^wlx' | head -n1)
fi

if [ -z "$IFACE" ]; then
    echo "[ERROR] No AR9271 (ath9k_htc) dongle found. Is it plugged in?"
    echo "        Check with:  lsusb | grep -i atheros   (want 0cf3:9271)"
    exit 1
fi

echo "[*] Using interface: $IFACE   mesh IP: $MESH_IP"

echo "[*] Releasing interface from NetworkManager..."
sudo nmcli device set "$IFACE" managed no
sleep 1

echo "[*] Loading batman-adv module..."
sudo modprobe batman-adv

echo "[*] Configuring IBSS..."
sudo ip link set "$IFACE" down
sudo iw dev "$IFACE" set type ibss
sudo ip link set "$IFACE" mtu 1532
sudo ip link set "$IFACE" up
sleep 2

echo "[*] Joining elfaro-mesh (2412 MHz)..."
sudo iw dev "$IFACE" ibss join elfaro-mesh 2412 fixed-freq
sleep 3

echo "[*] Bringing up bat0..."
sudo batctl if add "$IFACE"
sudo ip link set up dev bat0
sudo ip addr add "$MESH_IP" dev bat0

echo ""
echo "=== Status ==="
iw dev "$IFACE" info | grep -E "type|ssid" || true
ip addr show bat0 | grep inet || true
echo ""
echo "[OK] Mesh node ready. Neighbors (wait a few seconds):"
sleep 5
sudo batctl n
