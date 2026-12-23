"""486 r2: POST /checkout + GET /metrics nyata (http.server lokal),
span manual per tahap, log JSON, diagnosis dari data."""
import json, pathlib, random, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = pathlib.Path(__file__).parent
rng = random.Random(42)
metrik = {}          # (route,status) -> count ; label TANPA requestId/userId
bucket = {"<100":0, "100-500":0, ">500":0}
log = []
lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path != "/metrics": self.send_response(404); self.end_headers(); return
        baris = [f'http_requests_total{{route="{r}",status="{s}"}} {c}'
                 for (r,s),c in sorted(metrik.items())]
        baris += [f'http_duration_bucket{{le="{k}"}} {v}' for k,v in bucket.items()]
        body = ("\n".join(baris)+"\n").encode()
        self.send_response(200); self.send_header("Content-Type","text/plain")
        self.send_header("Content-Length",str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        if self.path != "/checkout": self.send_response(404); self.end_headers(); return
        rid = f"req-{len(log)+1:03d}"; mulai = time.perf_counter(); gagal = None
        for tahap, (lo,hi) in [("cek_stok",(0.005,0.03)), ("pembayaran",(0.02,0.12))]:
            t0 = time.perf_counter(); time.sleep(rng.uniform(lo,hi))
            if tahap == "pembayaran" and rng.random() < 0.20: gagal = tahap
            with lock:
                log.append({"requestId":rid,"tahap":tahap,
                            "durationMs":round((time.perf_counter()-t0)*1000,1),
                            "gagal": gagal == tahap})
            if gagal: break
        durasi_ms = (time.perf_counter()-mulai)*1000
        status = 500 if gagal else 200
        with lock:
            metrik[("POST /checkout",status)] = metrik.get(("POST /checkout",status),0)+1
            bucket["<100" if durasi_ms<100 else "100-500" if durasi_ms<=500 else ">500"] += 1
        body = json.dumps({"requestId":rid,"status":status}).encode()
        self.send_response(status); self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)

srv = ThreadingHTTPServer(("127.0.0.1",0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"
for _ in range(40):
    req = urllib.request.Request(base+"/checkout", data=b"{}", method="POST")
    try: urllib.request.urlopen(req).read()
    except urllib.error.HTTPError: pass
metrics = urllib.request.urlopen(base+"/metrics").read().decode()
srv.shutdown()
(HERE/"metrics.txt").write_text(metrics)
(HERE/"log-span.jsonl").write_text("\n".join(json.dumps(x) for x in log)+"\n")
print(metrics, end="")
total = sum(metrik.values()); error = metrik.get(("POST /checkout",500),0)
assert total == 40 and "requestId" not in metrics and "userId" not in metrics
per_tahap = {}
for x in log: per_tahap.setdefault(x["tahap"],[]).append(x)
rata = {t: round(sum(x["durationMs"] for x in v)/len(v),1) for t,v in per_tahap.items()}
print("rata-rata durationMs per tahap:", rata, "| error:", error, "/", total)
diagnosis = (f"Pembayaran adalah bottleneck sekaligus sumber error: rata-rata "
  f"{rata['pembayaran']} ms vs cek_stok {rata['cek_stok']} ms, dan {error} dari "
  f"{total} request gagal ({error/total:.0%}) semuanya di tahap pembayaran "
  f"(log-span.jsonl). Bucket durasi: {bucket}. Alert: error rate POST /checkout "
  f"> 10% selama 5 menit atau request >500 ms > 5%.")
(HERE/"diagnosis.md").write_text("# Diagnosis 486 r2\n\n"+diagnosis+"\n")
print(diagnosis)
print("486 r2 OK")
