# API mini pola Express (middleware chain) disimulasikan stdlib: urutan pendaftaran menentukan keamanan.
class App:
    def __init__(self): self.stack = []; self.log = []
    def use(self, fn, prefix=None): self.stack.append((prefix, fn))
    def route(self, method, path, handler): self.stack.append((None, ("route", method, path, handler)))
    def handle(self, method, path, headers=None, body=None):
        req = dict(method=method, path=path, headers=headers or {}, body=body or {})
        def run(i):
            if i >= len(self.stack): return 404, "not found"
            prefix, item = self.stack[i]
            if prefix and not path.startswith(prefix): return run(i + 1)
            if isinstance(item, tuple):
                _, m, p, h = item
                pat = p.split("/"); seg = path.split("/")
                if m == method and len(pat) == len(seg) and all(a.startswith(":") or a == b for a, b in zip(pat, seg)):
                    return h(req)
                return run(i + 1)
            return item(req, lambda: run(i + 1))
        return run(0)

def build(auth_first=True):
    app = App(); produk = [{"id": 1, "nama": "Kopi", "harga": 15000}]
    def logger(req, nxt): app.log.append(f"{req['method']} {req['path']}"); return nxt()
    def auth(req, nxt):
        return nxt() if req["headers"].get("x-api-key") == "rahasia123" else (401, "unauthorized")
    def validasi(req, nxt):
        b = req["body"]
        return (400, "tidak valid") if not b.get("nama") or b.get("harga", 0) <= 0 else nxt()
    app.use(logger)
    if auth_first: app.use(auth, "/admin")
    app.route("GET", "/produk", lambda req: (200, produk))
    app.route("GET", "/produk/:id", lambda req: (200, produk[0]))
    app.stack.append((None, ("route", "POST", "/produk",
        lambda req: (201, req["body"]))))
    # validasi khusus POST: sisipkan sebelum route POST
    app.stack.insert(-1, (None, lambda req, nxt: validasi(req, nxt) if req["method"] == "POST" and req["path"] == "/produk" else nxt()))
    app.route("GET", "/admin/statistik", lambda req: (200, {"total": len(produk)}))
    if not auth_first: app.use(auth, "/admin")  # auth di bawah route: tidak pernah tercapai
    return app

app = build()
assert app.handle("GET", "/produk")[0] == 200
assert app.handle("POST", "/produk", body={"nama": "Teh", "harga": 8000})[0] == 201
assert app.handle("POST", "/produk", body={"nama": "", "harga": 0})[0] == 400
assert app.handle("GET", "/admin/statistik")[0] == 401
assert app.handle("GET", "/admin/statistik", {"x-api-key": "rahasia123"})[0] == 200
assert app.handle("GET", "/tidak-ada")[0] == 404
salah = build(auth_first=False)
assert salah.handle("GET", "/admin/statistik")[0] == 200  # bukti auth di bawah route = bocor
print("533 r2 PASS 5 skenario + drill urutan auth; log:", app.log)
