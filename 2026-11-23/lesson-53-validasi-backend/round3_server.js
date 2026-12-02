const http = require('http');
const assert = require('assert');
const users = [];
const server = http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/users') {
    let body = '';
    req.on('data', c => body += c);
    req.on('end', () => {
      let d; try { d = JSON.parse(body); } catch { res.writeHead(400, {'Content-Type':'application/json'}); return res.end(JSON.stringify({ error: 'JSON tidak valid' })); }
      if (!d.nama || d.nama.length < 3 || !/^[^\s@]+@[^\s@]+$/.test(d.email || '')) {
        res.writeHead(422, {'Content-Type':'application/json'}); return res.end(JSON.stringify({ error: 'validasi gagal', field: !d.nama ? 'nama' : 'email' }));
      }
      users.push(d); res.writeHead(201, {'Content-Type':'application/json'}); res.end(JSON.stringify({ id: users.length, ...d }));
    });
  } else { res.writeHead(404, {'Content-Type':'application/json'}); res.end(JSON.stringify({ error: 'tidak ditemukan' })); }
});
server.listen(0, async () => {
  const port = server.address().port;
  const post = async (b) => { const r = await fetch(`http://127.0.0.1:${port}/users`, { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(b) }); return [r.status, await r.json()]; };
  const [s1, j1] = await post({ nama: 'Brio', email: '[EMAIL-REDACTED]' });
  const [s2] = await post({ nama: 'Bo', email: 'x' });
  const [s3] = await post({ nama: 'Ani', email: '[EMAIL-REDACTED]' });
  assert.strictEqual(s1, 201); assert.strictEqual(j1.id, 1);
  assert.strictEqual(s2, 422); assert.strictEqual(s3, 201);
  assert.strictEqual(users.length, 2);
  console.log('L53R3 POST valid=201 (id 1,2), invalid=422, total users=', users.length);
  console.log('L53R3 PASS');
  server.close();
});
