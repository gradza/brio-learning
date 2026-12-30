"""Router + middleware gaya WSGI mini, stdlib saja."""
import re, json

class Router:
    def __init__(self): self.routes=[]
    def add(self, method, pattern, handler):
        regex=re.compile("^"+re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern)+"$")
        self.routes.append((method,regex,handler))
    def dispatch(self, method, path):
        for m,regex,h in self.routes:
            if m==method and (match:=regex.match(path)):
                return h(**match.groupdict())
        return 404, {"error":"not found"}

def with_logging(handler, log):
    def wrapped(**kw):
        log.append("masuk"); result=handler(**kw); log.append("keluar"); return result
    return wrapped

def require_token(handler):
    def wrapped(**kw):
        if kw.pop("token",None)!="rahasia": return 401,{"error":"unauthorized"}
        return handler(**kw)
    return wrapped

if __name__=="__main__":
    log=[]; r=Router()
    r.add("GET","/users/{id}", with_logging(lambda id:(200,{"id":id}),log))
    r.add("GET","/admin", require_token(lambda:(200,{"ok":True})))
    assert r.dispatch("GET","/users/42")==(200,{"id":"42"}) and log==["masuk","keluar"]
    assert r.dispatch("GET","/tidak-ada")[0]==404
    assert r.dispatch("POST","/users/42")[0]==404  # method ikut dicocokkan
    assert r.dispatch("GET","/admin")[0]==401
    print("533 OK routing param/404/method + middleware log & auth")
