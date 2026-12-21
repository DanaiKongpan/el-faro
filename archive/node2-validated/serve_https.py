import http.server, ssl, os
os.chdir("/home/el-faro/elfaro")
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain("cert.pem", "key.pem")
httpd = http.server.HTTPServer(("0.0.0.0", 5500),
                               http.server.SimpleHTTPRequestHandler)
httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
print("HTTPS frontend on https://0.0.0.0:5500")
httpd.serve_forever()
