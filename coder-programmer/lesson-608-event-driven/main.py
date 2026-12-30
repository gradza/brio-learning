"""Event-driven pendaftaran + konsumen idempotent (lesson 608).

Bus event simulasi: produsen menerbitkan event berbentuk lampau, tiap
konsumen berlangganan jenis event-nya. Konsumen email idempotent:
event_id yang sudah diproses disimpan di set, duplikat dilewati —
efek (email terkirim) terjadi tepat sekali walau event datang dua kali.
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Event:
    event_id: str
    jenis: str          # bentuk lampau: PenggunaTerdaftar, dst.
    data: dict = field(default_factory=dict)


class BusEvent:
    def __init__(self) -> None:
        self.pelanggan: dict[str, list] = {}

    def langganan(self, jenis: str, konsumen) -> None:
        self.pelanggan.setdefault(jenis, []).append(konsumen)

    def terbitkan(self, event: Event) -> None:
        for konsumen in self.pelanggan.get(event.jenis, []):
            konsumen.tangani(event)


class KonsumenEmailVerifikasi:
    """Idempotent: set event_id yang sudah diproses."""

    def __init__(self) -> None:
        self.sudah_diproses: set[str] = set()
        self.email_terkirim: list[str] = []

    def tangani(self, event: Event) -> None:
        if event.event_id in self.sudah_diproses:
            return  # duplikat: lewati, efek tidak berulang
        self.sudah_diproses.add(event.event_id)
        self.email_terkirim.append(event.data["email"])


class KonsumenProfil:
    def __init__(self) -> None:
        self.profil: dict[str, dict] = {}

    def tangani(self, event: Event) -> None:
        # Upsert: menangani ulang event yang sama menghasilkan profil sama.
        self.profil[event.data["pengguna_id"]] = {"nama": event.data["nama"]}


class KonsumenAnalitik:
    def __init__(self) -> None:
        self.hitung: dict[str, int] = {}

    def tangani(self, event: Event) -> None:
        self.hitung[event.jenis] = self.hitung.get(event.jenis, 0) + 1


def main() -> None:
    bus = BusEvent()
    email, profil, analitik = (KonsumenEmailVerifikasi(),
                               KonsumenProfil(), KonsumenAnalitik())
    bus.langganan("PenggunaTerdaftar", analitik)
    bus.langganan("EmailVerifikasiDiminta", email)
    bus.langganan("ProfilDibuat", profil)

    bus.terbitkan(Event("evt-1", "PenggunaTerdaftar",
                        {"pengguna_id": "u1", "email": "[EMAIL-REDACTED]"}))
    minta = Event("evt-2", "EmailVerifikasiDiminta",
                  {"pengguna_id": "u1", "email": "[EMAIL-REDACTED]"})
    bus.terbitkan(minta)
    bus.terbitkan(minta)  # pengiriman ulang (at-least-once) -> duplikat
    bus.terbitkan(minta)  # dan sekali lagi
    bus.terbitkan(Event("evt-3", "ProfilDibuat",
                        {"pengguna_id": "u1", "nama": "Brio"}))

    assert email.email_terkirim == ["[EMAIL-REDACTED]"], email.email_terkirim
    assert profil.profil == {"u1": {"nama": "Brio"}}
    assert analitik.hitung == {"PenggunaTerdaftar": 1}
    print("PASS lesson-608: 3 event lampau diterbitkan; EmailVerifikasiDiminta "
          "dikirim 3x (duplikat) tetapi email terkirim tepat 1x "
          "(idempotent via set event_id)")


if __name__ == "__main__":
    main()
