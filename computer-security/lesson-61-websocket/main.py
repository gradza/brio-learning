"""WebSocket: CSWSH (Origin tak divalidasi) & otorisasi per pesan (simulasi lab lokal)."""

ORIGIN_IZIN = {"https://app.lab.local"}
# sesi lab: token -> pengguna; channel: nama -> pemilik
SESI = {"token-a": "user-a", "token-b": "user-b"}
CHANNEL = {"user-a": "user-a", "user-b": "user-b", "admin": "admin"}

def handshake_rentan(origin, cookie_sesi):
    """Hanya cek cookie; Origin diabaikan -> situs jahat bisa membuka koneksi atas nama korban."""
    return cookie_sesi in SESI

def handshake_aman(origin, cookie_sesi, token_csrf_ws):
    return origin in ORIGIN_IZIN and cookie_sesi in SESI and token_csrf_ws == f"csrf-{cookie_sesi}"

def subscribe_rentan(pengguna, channel):
    return True  # percaya field channel dari klien

def subscribe_aman(pengguna, channel):
    """Otorisasi per pesan: hanya channel milik sendiri (atau publik)."""
    return CHANNEL.get(channel) == pengguna

# Ronde 1: CSWSH — origin jahat + cookie korban lolos di rentan, ditolak di aman
assert handshake_rentan("https://jahat.example", "token-a") is True
assert handshake_aman("https://jahat.example", "token-a", "csrf-token-a") is False
assert handshake_aman("https://app.lab.local", "token-a", "csrf-token-a") is True
assert handshake_aman("https://app.lab.local", "token-a", "salah") is False

# Ronde 2: otorisasi pesan — user-a mengubah channel ke user-b/admin
assert subscribe_rentan("user-a", "user-b") is True
assert subscribe_aman("user-a", "user-b") is False
assert subscribe_aman("user-a", "admin") is False
assert subscribe_aman("user-a", "user-a") is True

# Ronde 3: auth hanya di handshake tidak cukup — tiap pesan penting dicek ulang kepemilikannya
pesan = [("user-a", "user-a"), ("user-a", "user-b"), ("user-b", "user-b"), ("user-b", "admin")]
diterima = [p for p in pesan if subscribe_aman(*p)]
assert diterima == [("user-a", "user-a"), ("user-b", "user-b")]
print("61 websocket: CSWSH tertolak Origin+token, otorisasi per pesan menolak channel orang lain OK")
