
"""486 r3: GET /orders + /internal/metrics nyata, 30 request, span+traceId.
Tanpa data sensitif di log. Server lokal http.server (bukan Express)."""
import json, pathlib, statistics, threading, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE=pathlib.Path(__file__).parent
metrik={}; durasi={}; aktif=[0]; aktif_max=[0]; spans=[]; logs=[]
lock=threading.Lock(); urut=[0]

def catat(route,status,ms):
    kelas=f"{status//100}xx"
    with lock:
        metrik[(route,kelas)]=metrik.get((route,kelas),0)+1
        durasi.setdefault(route,[]).append(ms)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _kirim(self,status,obj):
        body=json.dumps(obj).encode()
        self.send_response(status);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)));self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        mulai=time.perf_counter()
        if self.path=="/internal/metrics":
            ringkas={}
            for (route,kelas),c in sorted(metrik.items()):
                ringkas.setdefault(route,{})[kelas]=c
            p95={r:round(sorted(v)[max(0,int(0.95*len(v))-1)],1) for r,v in durasi.items()}
            rata={r:round(statistics.mean(v),1) for r,v in durasi.items()}
            self._kirim(200,{"requests":ringkas,"rataMs":rata,"p95Ms":p95,
                             "aktif":aktif[0],"aktifMax":aktif_max[0]})
            return
        if self.path.startswith("/orders"):
            with lock:
                urut[0]+=1; tid=f"trace-{urut[0]:03d}"
                aktif[0]+=1; aktif_max[0]=max(aktif_max[0],aktif[0])
            status=200
            try:
                for nama,detik in [("db.query",0.01),
                                   ("payment.api",0.30 if "scenario=slow" in self.path else 0.02)]:
                    t0=time.perf_counter(); time.sleep(detik)
                    gagal = nama=="payment.api" and "scenario=error" in self.path
                    span={"traceId":tid,"span":nama,
                          "durationMs":round((time.perf_counter()-t0)*1000,1),
                          "status":"error" if gagal else "ok"}
                    with lock: spans.append(span); logs.append(span)
                    if gagal: status=502; break
            finally:
                with lock: aktif[0]-=1
            catat("GET /orders",status,(time.perf_counter()-mulai)*1000)
            self._kirim(status,{"traceId":tid,"status":status}); return
        self._kirim(404,{"error":"tidak ditemukan"})

srv=ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=srv.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{srv.server_address[1]}"
for jalur,jumlah in [("/orders",20),("/orders?scenario=slow",7),("/orders?scenario=error",3)]:
    for _ in range(jumlah):
        try: urllib.request.urlopen(base+jalur).read()
        except urllib.error.HTTPError: pass
metrics=json.loads(urllib.request.urlopen(base+"/internal/metrics").read())
srv.shutdown()
(HERE/"metrics.json").write_text(json.dumps(metrics,indent=2))
(HERE/"span-log.jsonl").write_text("\n".join(json.dumps(s) for s in logs)+"\n")
print(json.dumps(metrics,indent=2))
total=sum(metrics["requests"]["GET /orders"].values())
error=metrics["requests"]["GET /orders"].get("5xx",0)
assert total==30 and error==3 and abs(error/total-0.10)<1e-9
pay=[s for s in spans if s["span"]=="payment.api"]
db=[s for s in spans if s["span"]=="db.query"]
assert len(db)==30 and sum(1 for s in pay if s["status"]=="error")==3
lambat=max(pay,key=lambda s:s["durationMs"])
print(f"total={total} error={error} errorRate={error/total:.0%} "
      f"payment.api terlambat={lambat['durationMs']}ms ({lambat['traceId']})")
catatan=(f"Gejala metrik: GET /orders 30 request, 3x 5xx (error rate 10%), "
 f"p95 {metrics['p95Ms']['GET /orders']} ms.\n"
 f"Bukti trace/log: span payment.api terlambat {lambat['durationMs']} ms "
 f"({lambat['traceId']}); 3 span payment.api status error; db.query normal.\n"
 "Akar masalah: layanan pembayaran lambat/gagal, bukan database.\n"
 "Mitigasi: timeout+circuit breaker payment.api, retry terbatas idempoten, "
 "alert error rate >5% / p95 >500 ms.\n")
(HERE/"catatan-insiden.md").write_text("# Catatan insiden 486 r3\n\n"+catatan)
print(catatan,end="")
print("486 r3 OK")
