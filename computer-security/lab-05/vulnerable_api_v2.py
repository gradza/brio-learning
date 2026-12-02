#!/usr/bin/env python3
"""
LAB LOKAL RONDE 2 — API v2 SENGAJA RENTAN (milik sendiri, localhost saja).
Python stdlib SAJA (http.server + json). TIDAK ada framework, TIDAK ada
tool eksternal, TIDAK ada target luar. Jalankan: python3 vulnerable_api_v2.py
Lalu di terminal lain: python3 exploit_ronde2.py
Port: 127.0.0.1:8766 (beda dari ronde 1 agar tidak bentrok)

Perluasan dari ronde 1 (sudut serang berbeda — endpoint gaya /api/v2/orders/<id>):
  [A] BOLA — GET /api/v2/orders/<id> tidak memeriksa apakah order itu
      milik pemilik token. Ubah ID -> baca pesanan pengguna lain.
  [B] Excessive data exposure — respons order mengembalikan SELURUH record,
      termasuk field yang tidak ditampilkan UI: nomor kartu (palsu),
      alamat lengkap, telepon, catatan internal, harga modal.
  [C] Mass assignment — PUT /api/v2/orders/<id> dan PATCH /api/v2/users/<id>
      menggabungkan SEMUA field JSON dari body, termasuk `role`,
      `is_admin`, `total`, `status`, `user_id`.

Semua data PALSU (nama/alamat/kartu contoh), bukan data orang nyata.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

USERS = {
    101: {"id": 101, "name": "Citra", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-812-0000-0101",
          "address": "Jl. Melati No. 10, Jakarta (CONTOH)",
          "password_hash": "FAKE-HASH-citra-$2b$12$contoh-bukan-asli"},
    102: {"id": 102, "name": "Dedi", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-813-0000-0102",
          "address": "Jl. Kenanga No. 22, Bandung (CONTOH)",
          "password_hash": "FAKE-HASH-dedi-$2b$12$contoh-bukan-asli"},
    103: {"id": 103, "name": "Eka", "email": "[EMAIL-REDACTED]",
          "role": "user", "is_admin": False, "phone": "+62-814-0000-0103",
          "address": "Jl. Anggrek No. 5, Surabaya (CONTOH)",
          "password_hash": "FAKE-HASH-eka-$2b$12$contoh-bukan-asli"},
}
# Token demo (bukan token sungguhan): token -> user_id
TOKENS = {"token-101": 101, "token-102": 102, "token-103": 103}

# Pesanan: 5001 milik 101 (Citra, pengguna penguji); 5000 & 5002 milik 102 (Dedi);
# 5003 milik 103 (Eka). ID berurutan & bisa ditebak — sengaja, untuk latihan enumerasi.
ORDERS = {
    5000: {"id": 5000, "user_id": 102, "owner_name": "Dedi",
           "owner_email": "[EMAIL-REDACTED]", "owner_phone": "+62-813-0000-0102",
           "shipping_address": "Jl. Kenanga No. 22, Bandung (CONTOH)",
           "items": ["Kabel USB-C"], "total": 85000, "status": "paid",
           "card_number": "FAKE-CARD-4111-1111-1111-1111",
           "cost_price": 40000, "internal_note": "CONTOH: pelanggan prioritas, jangan kenakan ongkir"},
    5001: {"id": 5001, "user_id": 101, "owner_name": "Citra",
           "owner_email": "[EMAIL-REDACTED]", "owner_phone": "+62-812-0000-0101",
           "shipping_address": "Jl. Melati No. 10, Jakarta (CONTOH)",
           "items": ["Mouse wireless"], "total": 250000, "status": "paid",
           "card_number": "FAKE-CARD-5500-0000-0000-0004",
           "cost_price": 150000, "internal_note": "CONTOH: stok gudang A"},
    5002: {"id": 5002, "user_id": 102, "owner_name": "Dedi",
           "owner_email": "[EMAIL-REDACTED]", "owner_phone": "+62-813-0000-0102",
           "shipping_address": "Jl. Kenanga No. 22, Bandung (CONTOH)",
           "items": ["Keyboard mekanikal", "Mouse pad XL"], "total": 1250000,
           "status": "shipped",
           "card_number": "FAKE-CARD-4111-1111-1111-1111",
           "cost_price": 700000, "internal_note": "CONTOH: pelanggan prioritas, jangan kenakan ongkir"},
    5003: {"id": 5003, "user_id": 103, "owner_name": "Eka",
           "owner_email": "[EMAIL-REDACTED]", "owner_phone": "+62-814-0000-0103",
           "shipping_address": "Jl. Anggrek No. 5, Surabaya (CONTOH)",
           "items": ["Monitor 27 inci"], "total": 3200000, "status": "processing",
           "card_number": "FAKE-CARD-3400-0000-0000-009",
           "cost_price": 2400000, "internal_note": "CONTOH: cek garansi distributor dulu"},
}

# Field yang TIDAK ditampilkan UI pesanan biasa, tapi ikut terkirim di respons:
SENSITIVE_ORDER_FIELDS = ["card_number", "cost_price", "internal_note",
                          "owner_phone", "shipping_address"]


class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth(self):
        tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
        return TOKENS.get(tok)  # None bila token tidak dikenal

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return None

    def do_GET(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        # GET /api/v2/orders/<id>
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v2" \
                and parts[2] == "orders" and parts[3].isdigit():
            oid = int(parts[3])
            if oid not in ORDERS:
                return self._send(404, {"error": "not found"})
            # [A] TIDAK ada cek kepemilikan: uid boleh != ORDERS[oid]["user_id"] -> BOLA
            # [B] Mengembalikan SELURUH dict order, termasuk field sensitif
            return self._send(200, ORDERS[oid])
        # GET /api/v2/users/<id> (untuk kontrol pembanding)
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v2" \
                and parts[2] == "users" and parts[3].isdigit():
            target = int(parts[3])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            return self._send(200, USERS[target])
        return self._send(404, {"error": "not found"})

    def do_PUT(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v2" \
                and parts[2] == "orders" and parts[3].isdigit():
            oid = int(parts[3])
            if oid not in ORDERS:
                return self._send(404, {"error": "not found"})
            data = self._read_json()
            if data is None:
                return self._send(400, {"error": "bad json"})
            # [A] lagi: tidak ada cek kepemilikan. [C] mass assignment:
            # semua key dari body langsung di-merge (total, status, user_id, ...).
            ORDERS[oid].update(data)
            return self._send(200, ORDERS[oid])
        return self._send(404, {"error": "not found"})

    def do_PATCH(self):
        uid = self._auth()
        if uid is None:
            return self._send(401, {"error": "unauthorized"})
        parts = self.path.strip("/").split("/")
        if len(parts) == 4 and parts[0] == "api" and parts[1] == "v2" \
                and parts[2] == "users" and parts[3].isdigit():
            target = int(parts[3])
            if target not in USERS:
                return self._send(404, {"error": "not found"})
            data = self._read_json()
            if data is None:
                return self._send(400, {"error": "bad json"})
            # [A] lagi: tidak ada cek kepemilikan. [C] mass assignment:
            # semua key dari body langsung di-merge, termasuk role/is_admin.
            USERS[target].update(data)
            return self._send(200, USERS[target])
        return self._send(404, {"error": "not found"})

    def log_message(self, *a):  # diamkan log akses bawaan
        pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8766), H).serve_forever()
