"""Kontrak publik entity session: siapa yang login. Diimpor fitur lewat sini saja."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Session:
    user_id: str | None

    @property
    def sudah_login(self) -> bool:
        return self.user_id is not None


def session_tamu() -> Session:
    return Session(user_id=None)
