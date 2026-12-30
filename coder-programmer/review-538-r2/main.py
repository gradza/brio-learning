# Navigasi mobile: tumpukan rute push/pop seperti Navigator Flutter
class Navigator:
    def __init__(self): self.stack=["/"]
    def push(self, r): self.stack.append(r)
    def pop(self): return self.stack.pop() if len(self.stack)>1 else None
    @property
    def current(self): return self.stack[-1]
nav=Navigator(); nav.push("/produk"); nav.push("/produk/42")
assert nav.current=="/produk/42" and nav.pop()=="/produk/42" and nav.current=="/produk"
print("PASS review-538-r2 stack navigasi", nav.stack)
