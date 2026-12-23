# 492 Serverless webhook — handler stateless lokal (simulasi).
# 3 event: valid, body kosong, nama sangat panjang. Idempotency key:
# event sama 2x hanya diproses 1x. State di store eksternal simulasi,
# BUKAN disk lokal (filesystem serverless bersifat sementara).
import hashlib
import json

MAKS_NAMA = 100


class StoreEksternal:
    # Simulasi DynamoDB/Redis: hidup di luar handler, bertahan antar-invokasi.
    def __init__(self):
        self.data = {}
        self.jumlah_proses = 0


def handler(event, store):
    # Stateless: semua state dibaca/ditulis ke store, tidak ada variabel global
    # yang diandalkan antar-invokasi dan tidak menulis disk lokal.
    body = event.get("body") or ""
    if not body.strip():
        return {"status": 400, "error": "body kosong"}
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        return {"status": 400, "error": "JSON tidak valid"}

    nama = str(payload.get("nama", "")).strip()
    if not nama:
        return {"status": 400, "error": "nama wajib"}
    if len(nama) > MAKS_NAMA:
        return {"status": 400, "error": f"nama terlalu panjang (>{MAKS_NAMA})"}

    kunci = event.get("headers", {}).get("Idempotency-Key") or \
        hashlib.sha256(body.encode()).hexdigest()
    if kunci in store.data:
        return {"status": 200, "duplikat": True, "hasil": store.data[kunci]}

    store.jumlah_proses += 1
    hasil = {"sapaan": f"Halo, {nama}!", "urutan_proses": store.jumlah_proses}
    store.data[kunci] = hasil
    return {"status": 200, "duplikat": False, "hasil": hasil}


def buat_event(payload, kunci=None):
    event = {"headers": {}, "body": json.dumps(payload)}
    if kunci:
        event["headers"]["Idempotency-Key"] = kunci
    return event


def main():
    store = StoreEksternal()

    # Event 1: valid.
    e1 = buat_event({"nama": "Melatix"}, kunci="evt-001")
    r1 = handler(e1, store)
    assert r1["status"] == 200 and r1["hasil"]["sapaan"] == "Halo, Melatix!"
    assert r1["duplikat"] is False

    # Event sama dikirim ulang (retry pengirim): hanya diproses 1x.
    r1b = handler(e1, store)
    assert r1b["status"] == 200 and r1b["duplikat"] is True
    assert r1b["hasil"] == r1["hasil"] and store.jumlah_proses == 1

    # Event 2: body kosong.
    r2 = handler({"headers": {}, "body": ""}, store)
    assert r2["status"] == 400 and "kosong" in r2["error"]

    # Event 3: nama sangat panjang.
    r3 = handler(buat_event({"nama": "A" * 5000}, kunci="evt-003"), store)
    assert r3["status"] == 400 and "terlalu panjang" in r3["error"]
    assert store.jumlah_proses == 1, "event invalid tidak boleh diproses"

    # Invokasi "dingin" baru (handler dibuat ulang) tetap ingat idempotency
    # karena state di store eksternal, bukan memori/disk lokal handler.
    r1c = handler(e1, store)
    assert r1c["duplikat"] is True and store.jumlah_proses == 1

    # Event valid lain dengan kunci berbeda diproses normal.
    r4 = handler(buat_event({"nama": "Brio"}, kunci="evt-002"), store)
    assert r4["status"] == 200 and store.jumlah_proses == 2

    print("492 Serverless webhook (handler stateless lokal, simulasi)")
    print(f"  valid -> {r1['status']} {r1['hasil']}")
    print(f"  kirim ulang event sama -> duplikat={r1b['duplikat']}, total proses={store.jumlah_proses - 1} saat itu")
    print(f"  body kosong -> {r2['status']} {r2['error']}")
    print(f"  nama 5000 char -> {r3['status']} {r3['error']}")
    print(f"  state di store eksternal: {len(store.data)} kunci idempotency, "
          f"total diproses={store.jumlah_proses}")
    print("OK 492 webhook stateless + idempotency: event sama 2x diproses 1x")


if __name__ == '__main__':
    main()
