#!/bin/bash
# El Faro - access point bring-up (hostapd + dnsmasq)
# Broadcasts the "ElFaro" WiFi so phones can reach the node by browser.
# Parametrized: auto-detects the AR9271 dongle instead of a hardcoded MAC.
#
# Usage:  sudo ./ap-up.sh
#
# Needs: hostapd, dnsmasq  (sudo apt install -y hostapd dnsmasq)
# Config files expected next to this script:
#   hostapd-elfaro.conf   dnsmasq-elfaro.conf
# This script copies them into place and starts both services.

set -e

AP_IP="192.168.50.1"
HOSTAPD_CONF="/etc/hostapd/elfaro.conf"
DNSMASQ_CONF="/etc/dnsmasq-elfaro.conf"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# --- Auto-detect the AR9271 (ath9k_htc) interface -----------------------------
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
if [ -z "$IFACE" ]; then
    IFACE=$(ls /sys/class/net/ | grep -E '^wlx' | head -n1)
fi
if [ -z "$IFACE" ]; then
    echo "[ERROR] No AR9271 (ath9k_htc) dongle found. Is it plugged in?"
    exit 1
fi
echo "[*] AP interface: $IFACE   AP IP: $AP_IP"

# --- Install config files, injecting the detected interface -------------------
sudo mkdir -p /etc/hostapd
sed "s/__IFACE__/$IFACE/g" "$SCRIPT_DIR/hostapd-elfaro.conf" | sudo tee "$HOSTAPD_CONF" >/dev/null
sed "s/__IFACE__/$IFACE/g" "$SCRIPT_DIR/dnsmasq-elfaro.conf" | sudo tee "$DNSMASQ_CONF" >/dev/null

# --- Release interface from NetworkManager, set static IP ---------------------
echo "[*] Releasing interface from NetworkManager..."
sudo nmcli device set "$IFACE" managed no
sleep 1
sudo ip link set "$IFACE" down
sudo ip addr flush dev "$IFACE"
sudo ip addr add "$AP_IP/24" dev "$IFACE"
sudo ip link set "$IFACE" up

# --- Start dnsmasq (DHCP only; port=0 avoids systemd-resolved conflict) -------
echo "[*] Starting dnsmasq (DHCP)..."
sudo pkill -f "dnsmasq.*elfaro" 2>/dev/null || true
sleep 1
sudo dnsmasq --conf-file="$DNSMASQ_CONF"

# --- Start hostapd (access point) ---------------------------------------------
echo "[*] Starting hostapd (AP)..."
sudo pkill hostapd 2>/dev/null || true
sleep 1
sudo hostapd -B "$HOSTAPD_CONF"

echo ""
echo "[OK] Access point 'ElFaro' is up on $IFACE ($AP_IP)."
echo "     Phone: connect to WiFi 'ElFaro' (pass: faro1234),"
echo "     then open  https://192.168.50.1:5500  in the browser."
