"""API /predict (stdlib http.server) untuk model L141.
Jalankan: python3 api.py  (port 8001). Uji: curl -X POST /predict."""
import json, pickle
from http.server import BaseHTTPRequestHandler, HTTPServer
MODEL = pickle.load(open("model.pkl", "rb"))
def predict_one(x, k=3):
    d = sorted(((abs(a - x[0]) + abs(b - x[1]), y) for (a, b), y in MODEL))
    votes = [y for _, y in d[:k]]
    return max(set(votes), key=votes.count)
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/predict":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        try:
            x = (float(data["petal_length"]), float(data["petal_width"]))
        except Exception:
            self.send_response(400); self.end_headers()
            self.wfile.write(b'{"error": "butuh petal_length & petal_width angka"}'); return
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps({"prediction": predict_one(x)}).encode())
    def log_message(self, *a): pass
if __name__ == "__main__":
    print("API /predict jalan di :8001"); HTTPServer(("127.0.0.1", 8001), H).serve_forever()
