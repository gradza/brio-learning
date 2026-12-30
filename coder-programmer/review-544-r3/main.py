# Pattern Observer + Factory ringkas
class Bus:
    def __init__(self): self.subs={}
    def on(self, ev, fn): self.subs.setdefault(ev,[]).append(fn)
    def emit(self, ev, data):
        for fn in self.subs.get(ev,[]): fn(data)
hasil=[]; bus=Bus(); bus.on("pesanan", lambda d: hasil.append(d["id"]))
bus.emit("pesanan", {"id": 7})
assert hasil==[7]
print("PASS review-544-r3 observer")
