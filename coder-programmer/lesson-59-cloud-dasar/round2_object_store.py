import os, json, hashlib, shutil
BASE = 'lesson-59-cloud-dasar/bucket-sim'
shutil.rmtree(BASE, ignore_errors=True)
os.makedirs(BASE + '/versi', exist_ok=True)
def put(key, data, versioning=True):
    v = len([f for f in os.listdir(BASE + '/versi') if f.startswith(key.replace('/', '_'))]) + 1 if versioning else 1
    path = f"{BASE}/versi/{key.replace('/', '_')}.v{v}"
    open(path, 'w').write(data)
    meta = {'key': key, 'versi': v, 'md5': hashlib.md5(data.encode()).hexdigest(), 'ukuran': len(data)}
    json.dump(meta, open(f'{BASE}/meta-{key.replace("/", "_")}.json', 'w'))
    return meta
def get(key, versi=None):
    files = sorted(f for f in os.listdir(BASE + '/versi') if f.startswith(key.replace('/', '_')))
    f = files[-1] if versi is None else f"{key.replace('/', '_')}.v{versi}"
    return open(f'{BASE}/versi/{f}').read()
m1 = put('foto/kucing.jpg', 'DATA-GAMBAR-v1')
m2 = put('foto/kucing.jpg', 'DATA-GAMBAR-v2-lebih-bagus')
assert get('foto/kucing.jpg') == 'DATA-GAMBAR-v2-lebih-bagus'
assert get('foto/kucing.jpg', versi=1) == 'DATA-GAMBAR-v1'
assert m2['versi'] == 2 and m1['md5'] != m2['md5']
print('L59R2 object store: put v1+v2, get terbaru=v2, get v1 tetap bisa, md5 berbeda')
print('L59R2 PASS')
