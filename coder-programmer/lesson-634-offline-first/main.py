# Outbox + idempotency key: kirim ulang tidak membuat data dobel di server
server={}
def terima(kunci, payload):
    if kunci in server: return "duplikat-diabaikan"
    server[kunci]=payload; return "diterima"
outbox=[("op-1",{"item":"kopi"}),("op-2",{"item":"teh"})]
hasil=[terima(k,p) for k,p in outbox]
hasil+= [terima(k,p) for k,p in outbox]  # retry sesudah timeout
assert hasil==["diterima","diterima","duplikat-diabaikan","duplikat-diabaikan"]
assert len(server)==2
print("PASS 634 outbox idempoten, retry aman")
