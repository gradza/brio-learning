# Pola Express disimulasikan stdlib (substitusi dicatat): urutan log membuktikan urutan eksekusi.
class App:
    def __init__(self): self.stack=[]; self.log=[]
    def use(self,fn,prefix=None): self.stack.append((prefix,fn))
    def route(self,m,p,h): self.stack.append((None,("r",m,p,h)))
    def handle(self,m,p,headers=None,body=None):
        req=dict(method=m,path=p,headers=headers or {},body=body or {})
        def run(i):
            if i>=len(self.stack): return 404,{"error":"not found"}
            prefix,item=self.stack[i]
            if prefix and not p.startswith(prefix): return run(i+1)
            if isinstance(item,tuple):
                _,mm,pp,h=item
                return h(req) if mm==m and pp==p else run(i+1)
            return item(req,lambda:run(i+1))
        return run(0)
app=App(); produk=[]
def logger(req,nxt): app.log.append(f"logger {req['method']} {req['path']}"); return nxt()
def json_body(req,nxt): app.log.append("express.json"); return nxt()
def require_key(req,nxt):
    app.log.append("requireApiKey")
    return nxt() if req["headers"].get("x-api-key")=="rahasia123" else (401,{"error":"unauthorized"})
def validasi(req,nxt):
    app.log.append("validasi")
    b=req["body"]
    ok=b.get("nama") and isinstance(b.get("stok"),(int,float)) and b["stok"]>=0
    return nxt() if ok else (400,{"error":"body tidak valid"})
app.use(logger); app.use(json_body)
app.route("GET","/api/produk",lambda req:(200,produk))
app.use(require_key,"/api/admin")
app.stack.append((None,lambda req,nxt: require_key(req,nxt) if req["method"]=="POST" and req["path"]=="/api/produk" else nxt()))
app.stack.append((None,lambda req,nxt: validasi(req,nxt) if req["method"]=="POST" and req["path"]=="/api/produk" else nxt()))
app.route("POST","/api/produk",lambda req:(201,req["body"]))
app.route("GET","/api/admin/laporan",lambda req:(200,{"total":len(produk)}))
assert app.handle("GET","/api/produk")[0]==200
assert app.handle("POST","/api/produk",body={"nama":"X","stok":1})[0]==401
assert app.handle("POST","/api/produk",{"x-api-key":"rahasia123"},{"stok":-1})[0]==400
assert app.handle("POST","/api/produk",{"x-api-key":"rahasia123"},{"nama":"X","stok":1})[0]==201
assert app.handle("GET","/tidak-ada")[0]==404
print("533 r3 PASS 5 skenario; urutan log:",app.log)
