import sys
sys.path.insert(0, 'lesson-60-networking')
from proxy_tls import connect_tls
def http_get_tls(host, path='/'):
    sock = connect_tls(host)
    sock.sendall(f'GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\nUser-Agent: brio-belajar\r\n\r\n'.encode())
    raw = b''
    while True:
        chunk = sock.recv(4096)
        if not chunk: break
        raw += chunk
    sock.close()
    head, _, body = raw.partition(b'\r\n\r\n')
    return int(head.split(b' ')[1]), body
status, body = http_get_tls('example.com')
assert status == 200 and b'Example Domain' in body
print(f'L60R2 HTTP mentah (TLS via CONNECT) ke example.com: status={status}, body {len(body)} byte, mengandung "Example Domain"')
print('L60R2 PASS')
