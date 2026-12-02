import socket, urllib.request, datetime, sys
sys.path.insert(0, 'lesson-60-networking')
from proxy_tls import connect_tls
host = 'example.com'
ips = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
ip4 = sorted({x[4][0] for x in ips if x[0] == socket.AF_INET})
assert ip4
with connect_tls(host) as ssock:
    cert = ssock.getpeercert(); tls = ssock.version()
exp = datetime.datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z').replace(tzinfo=datetime.timezone.utc)
sisa = (exp - datetime.datetime.now(datetime.timezone.utc)).days
with urllib.request.urlopen(f'https://{host}', timeout=10) as r:
    status = r.status
assert status == 200 and sisa > 0
print(f'L60R1 {host} IPv4={ip4} TLS={tls} sertifikat berlaku {sisa} hari lagi, HTTP={status}')
print('L60R1 PASS')
