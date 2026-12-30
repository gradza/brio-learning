"""Simulasi jujur stack navigasi: push/pop, parameter, hasil pop, guard. Flutter tidak terpasang."""
class NavigatorSim:
    def __init__(self, home): self.stack=[(home,{})]
    @property
    def current(self): return self.stack[-1]
    def push(self, route, **params):
        if route=="admin" and not params.get("logged_in"): raise PermissionError("guard: login dulu")
        self.stack.append((route,params))
    def pop(self, result=None):
        if len(self.stack)==1: raise IndexError("tidak bisa pop layar terakhir")
        self.stack.pop(); return result
if __name__=="__main__":
    nav=NavigatorSim("home"); nav.push("detail",id=42)
    assert nav.current==("detail",{"id":42})
    assert nav.pop("selesai")=="selesai" and nav.current[0]=="home"
    try: nav.push("admin"); raise AssertionError("guard harus menolak")
    except PermissionError: pass
    try: nav.pop(); raise AssertionError("pop terakhir harus gagal")
    except IndexError: pass
    print("538 OK simulasi push/pop/param/guard; main.dart ditulis, tidak dikompilasi")
