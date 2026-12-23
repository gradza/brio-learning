"""CSRF & session: token per-sesi, SameSite, rotasi anti-fixation, invalidasi logout (lab lokal)."""
import secrets

class App:
    def __init__(self):
        self.sessions = {}   # sid -> {user, csrf}
        self.emails = {}
    def login(self, user, preset_sid=None):
        if preset_sid: self.sessions.pop(preset_sid, None)  # rotasi: id pra-login mati
        sid = secrets.token_urlsafe(32)
        self.sessions[sid] = {"user": user, "csrf": secrets.token_urlsafe(32)}
        return sid
    def change_email(self, sid, email, csrf=None, same_site_cookie_sent=True):
        s = self.sessions.get(sid)
        if not s or not same_site_cookie_sent:
            return False
        if not csrf or not secrets.compare_digest(csrf, s["csrf"]):
            return False  # tanpa/salah token = CSRF ditolak walau cookie terkirim
        self.emails[s["user"]] = email
        return True
    def logout(self, sid): self.sessions.pop(sid, None)

def cookie_ok(header: str) -> bool:
    h = header.lower()
    return all(x in h for x in ("httponly", "secure", "samesite=lax")) or \
           all(x in h for x in ("httponly", "secure", "samesite=strict"))

app = App()
# Ronde 1: CSRF klasik — cookie korban terkirim tapi tanpa token -> ditolak; dengan token -> jalan
sid = app.login("korban-lab")
assert app.change_email(sid, "[EMAIL-REDACTED]") is False
assert app.change_email(sid, "[EMAIL-REDACTED]", csrf=app.sessions[sid]["csrf"]) is True
# Ronde 2: token sesi lain / kosong / SameSite menahan cookie lintas-situs
sid2 = app.login("lain-lab")
assert app.change_email(sid, "[EMAIL-REDACTED]", csrf=app.sessions[sid2]["csrf"]) is False
assert app.change_email(sid, "[EMAIL-REDACTED]", csrf="") is False
assert app.change_email(sid, "[EMAIL-REDACTED]", csrf=app.sessions[sid]["csrf"],
                        same_site_cookie_sent=False) is False
# Ronde 3: fixation mati oleh rotasi, logout menginvalidasi server-side, flag cookie lengkap
fixated = "id-ditanam"
sid3 = app.login("korban-lab", preset_sid=fixated)
assert fixated not in app.sessions and sid3 != fixated
app.logout(sid3)
assert app.change_email(sid3, "[EMAIL-REDACTED]", csrf="apa pun") is False
assert cookie_ok("session=x; HttpOnly; Secure; SameSite=Lax; Path=/")
assert not cookie_ok("session=x; Path=/")
print("44 csrf-session: token per-sesi + SameSite + rotasi + invalidasi logout OK")
