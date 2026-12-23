"""Simulasi offline-first: catatan lokal + outbox (stdlib-only).

Skenario: perangkat offline, pengguna menambah 3 catatan (tersimpan lokal,
masuk outbox berstatus queued). Sinkronisasi saat offline gagal dan tidak
menghilangkan antrean. Saat online, outbox terkirim satu per satu, tiap
catatan terkonfirmasi server sebelum lanjut ke berikutnya; urutan FIFO
dipertahankan. Idempotency key mencegah duplikat bila kirim ulang.
"""
import sys
import uuid


class Server:
    """Server pura-pura: menyimpan catatan per idempotency key."""

    def __init__(self):
        self.received = {}  # idempotency_key -> judul, urutan terima terjaga

    def push(self, key: str, title: str) -> str:
        if key in self.received:
            return "duplicate-ignored"
        self.received[key] = title
        return "confirmed"


class NoteStore:
    def __init__(self):
        self.notes = []   # catatan lokal: {key, title, status}
        self.online = False

    def add_note(self, title: str) -> dict:
        note = {"key": uuid.uuid4().hex, "title": title, "status": "queued"}
        self.notes.append(note)
        return note

    def outbox(self):
        return [n for n in self.notes if n["status"] == "queued"]

    def sync(self, server: Server) -> list[str]:
        """Kirim outbox satu per satu; berhenti di kegagalan pertama."""
        log = []
        if not self.online:
            log.append("offline: sinkronisasi ditunda, antrean tetap utuh")
            return log
        for note in list(self.outbox()):
            result = server.push(note["key"], note["title"])
            assert result in ("confirmed", "duplicate-ignored")
            note["status"] = "synced"
            log.append(f"terkirim+terkonfirmasi: {note['title']} ({result})")
        return log


def main() -> int:
    server = Server()
    store = NoteStore()  # mulai offline

    titles = ["Belanja mingguan", "Ide presentasi", "Catatan rapat"]
    for t in titles:
        store.add_note(t)
    assert [n["status"] for n in store.notes] == ["queued"] * 3
    print("offline: 3 catatan tersimpan lokal, status queued semua")

    log = store.sync(server)
    assert len(store.outbox()) == 3 and not server.received
    print(log[0])

    store.online = True
    for line in store.sync(server):
        print("online:", line)

    # Urutan terima server == urutan buat (FIFO), semua terkonfirmasi.
    assert list(server.received.values()) == titles
    assert all(n["status"] == "synced" for n in store.notes)
    assert store.outbox() == []

    # Kirim ulang catatan yang sama tidak menggandakan di server.
    first = store.notes[0]
    assert server.push(first["key"], first["title"]) == "duplicate-ignored"
    assert len(server.received) == 3
    print("idempotency: kirim ulang diabaikan server, tetap 3 catatan")
    print("PASS lesson-522-offline-first-mobile")
    return 0


if __name__ == "__main__":
    sys.exit(main())
