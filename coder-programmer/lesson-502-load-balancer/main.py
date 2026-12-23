"""502: round-robin 3 server, 12 request, lalu 1 server tidak sehat."""
class LoadBalancer:
    def __init__(self, server):
        self.server = list(server); self.i = 0; self.sehat = set(server)
    def berikutnya(self):
        for _ in range(len(self.server)):
            s = self.server[self.i % len(self.server)]; self.i += 1
            if s in self.sehat: return s
        return None

lb = LoadBalancer(["A","B","C"])
distribusi = [lb.berikutnya() for _ in range(12)]
print("12 request:", distribusi)
assert [distribusi.count(s) for s in "ABC"] == [4,4,4]
lb.sehat.discard("B")                    # B tidak sehat -> dilewati
sesudah = [lb.berikutnya() for _ in range(12)]
print("B tidak sehat:", sesudah)
assert "B" not in sesudah and sesudah.count("A") == 6 and sesudah.count("C") == 6
# Stateless: request mana pun dilayani instance mana pun; sesi di store bersama.
print("502 OK")
