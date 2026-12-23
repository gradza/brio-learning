# OAuth 2.0 & OIDC (id 36)

Authorization code flow + PKCE (code_verifier/challenge). Celah klasik: redirect_uri prefix/substring/regex longgar -> code ke domain penyerang; wajib allowlist eksak. state acak terikat sesi anti login-CSRF. Code sekali pakai, umur pendek, tukar server-ke-server; token jangan di URL (Referer/log/history).

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
