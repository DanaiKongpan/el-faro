#!/bin/bash
# El Faro - bring up the WiFi access point for phones
IFACE="wlx24ec998bb366"
AP_IP="192.168.50.1"

echo "[*] Releasing interface from NetworkManager..."
sudo nmcli device set $IFACE managed no
sleep 1

echo "[*] Stopping any conflicting services..."
sudo systemctl stop dnsmasq 2>/dev/null
sudo pkill hostapd 2>/dev/null
sleep 1

echo "[*] Configuring interface with static IP..."
sudo ip link set $IFACE down
sudo ip addr flush dev $IFACE
sudo ip addr add $AP_IP/24 dev $IFACE
sudo ip link set $IFACE up
sleep 1

echo "[*] Starting hostapd (access point)..."
sudo hostapd -B /etc/hostapd/elfaro.conf
sleep 2

echo "[*] Starting dnsmasq (DHCP for phones)..."
sudo dnsmasq --conf-file=/etc/dnsmasq-elfaro.conf
sleep 1

echo ""
echo "=== Access point status ==="
iw dev $IFACE info | grep -E "type|ssid|channel"
ip addr show $IFACE | grep inet
echo ""
echo "[OK] Network 'ElFaro' should now be visible. Password: faro1234"
echo "     Once connected, open in phone browser:  http://192.168.50.1:5500/index.html"
