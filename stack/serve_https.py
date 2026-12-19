#!/usr/bin/env python3
"""
El Faro - HTTPS frontend server.
Serves index.html over HTTPS on port 5500 using only the Python standard library
(no venv needed — runs with system python3).

HTTPS is required because mobile browsers block the microphone (getUserMedia)
on non-secure origins. cert.pem / key.pem must sit in this same directory.

Run:  python3 serve_https.py
"""
import http.server
import ssl
import os

# Serve files from the directory this script lives in.
os.chdir(os.path.dirname(os.path.abspath(__file__)) or ".")

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("cert.pem", "key.pem")

httpd = http.server.HTTPServer(
    ("0.0.0.0", 5500),
    http.server.SimpleHTTPRequestHandler,
)
httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
print("HTTPS frontend on https://0.0.0.0:5500")
httpd.serve_forever()
