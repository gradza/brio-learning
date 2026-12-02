# Helper: TLS ke host:443 lewat HTTP CONNECT proxy egress VM (cara kerja proxy HTTPS yang benar)
import os, socket, ssl, base64
from urllib.parse import urlparse
def connect_tls(host, timeout=10):
    p = urlparse(os.environ['https_proxy'])
    s = socket.create_connection((p.hostname, p.port), timeout=timeout)
    auth = base64.b64encode(f'{p.username}:{p.password}'.encode()).decode()
    s.sendall(f'CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\nProxy-Authorization: Basic {auth}\r\n\r\n'.encode())
    resp = b''
    while b'\r\n\r\n' not in resp:
        resp += s.recv(4096)
    assert b'200' in resp.split(b'\r\n')[0], resp[:100]
    return ssl.create_default_context().wrap_socket(s, server_hostname=host)
