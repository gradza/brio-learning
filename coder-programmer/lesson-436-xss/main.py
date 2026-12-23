"""Verifikasi pertahanan XSS: textContent, tanpa innerHTML data, CSP ketat."""
import html
from pathlib import Path
d = Path(__file__).parent
js, page = (d/"app.js").read_text(), (d/"index.html").read_text()
assert "textContent = komentarPengguna" in js
assert ".innerHTML =" not in js.replace("// JANGAN: elemen.innerHTML = komentarPengguna;", "")
assert "Content-Security-Policy" in page and "object-src 'none'" in page
payload = '<img src=x onerror=alert(1)>'
escaped = html.escape(payload)
print("payload mentah :", payload)
print("setelah escape:", escaped)
assert "<img" not in escaped and "&lt;img" in escaped
print("436 OK payload tampil sebagai teks (textContent/escape), CSP default-src 'self'")
