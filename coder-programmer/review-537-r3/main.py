# State terangkat (lifted state): dua "widget" berbagi state lewat induk
class Parent:
    def __init__(self): self.teks=""
    def on_changed(self, v): self.teks=v
    def render_a(self): return f"input:{self.teks}"
    def render_b(self): return f"pratinjau:{self.teks.upper()}"
p=Parent(); p.on_changed("halo")
assert p.render_a()=="input:halo" and p.render_b()=="pratinjau:HALO"
print("PASS review-537-r3 lifted state", p.render_a(), p.render_b())
