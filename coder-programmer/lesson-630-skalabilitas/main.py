# Stateless + load balancer round-robin: sesi di store bersama, bukan memori instance
SESI={}
class Instance:
    def __init__(self,nama): self.nama=nama
    def tangani(self, token):
        return self.nama, SESI.get(token)
instances=[Instance("a"),Instance("b"),Instance("c")]
SESI["t1"]="ani"
hasil=[instances[i%3].tangani("t1") for i in range(6)]
assert all(u=="ani" for _,u in hasil) and len({n for n,_ in hasil})==3
print("PASS 630 stateless: instance mana pun melayani sesi yang sama")
