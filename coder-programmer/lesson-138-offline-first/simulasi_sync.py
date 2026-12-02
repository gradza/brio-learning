"""Simulasi perilaku sync offline-first (cermin logika notes_app.dart):
matikan Wi-Fi -> tambah 3 catatan -> nyalakan lagi -> antrean terkirim."""
class NotesStore:
    def __init__(self):
        self.notes, self.outbox, self.online = [], [], True
    def save(self, text):
        n = {"text": text, "status": "Tersimpan lokal" if self.online else "Menunggu sync"}
        self.notes.append(n)
        if not self.online: self.outbox.append(n)
    def set_online(self, v):
        self.online = v
        if v:
            for n in self.outbox: n["status"] = "Tersinkron"
            self.outbox.clear()

s = NotesStore()
s.set_online(False)
for t in ["Belanja susu", "Telepon ibu", "Ide bounty baru"]:
    s.save(t)
print("Wi-Fi mati, 3 catatan:", [(n["text"], n["status"]) for n in s.notes])
assert all(n["status"] == "Menunggu sync" for n in s.notes)
assert len(s.outbox) == 3
s.set_online(True)
print("Wi-Fi nyala, sesudah sync:", [(n["text"], n["status"]) for n in s.notes])
assert all(n["status"] == "Tersinkron" for n in s.notes) and not s.outbox
print("OK: 3 catatan tersimpan lokal saat offline, tersinkron saat online.")
