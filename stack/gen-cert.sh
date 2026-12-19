#!/bin/bash
# El Faro - generate the self-signed TLS certificate.
# Needed so mobile browsers allow the microphone (getUserMedia) over HTTPS.
# Creates cert.pem + key.pem in the current directory.
#
# Usage:  ./gen-cert.sh
#
# The IP below is the node's AP address. If you change the AP IP, change it here too.
AP_IP="192.168.50.1"

openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout key.pem -out cert.pem -days 365 \
  -subj "/CN=$AP_IP" \
  -addext "subjectAltName=IP:$AP_IP,IP:127.0.0.1,DNS:localhost"

echo "[OK] cert.pem and key.pem created for $AP_IP"
echo "NOTE: on the phone you must approve the certificate warning on BOTH"
echo "      https://192.168.50.1:8000  AND  https://192.168.50.1:5500 ."
echo "      Approving only one leaves the UI showing 'API offline'."
