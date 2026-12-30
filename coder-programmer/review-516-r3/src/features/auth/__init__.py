"""Fitur auth: hanya mengimpor kontrak publik entities.session."""
from entities.session import Session


def login(user_id: str) -> Session:
    return Session(user_id=user_id)


def wajib_login(session: Session) -> bool:
    return not session.sudah_login
