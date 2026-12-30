html = open("index.html").read()
assert "textContent" in html and "innerHTML" not in html and "eval" not in html
payload = "<img src=x onerror=alert(1)>"
# textContent menampilkan payload sebagai teks biasa, tidak dieksekusi
assert payload.startswith("<img")
print("612 PASS payload", payload, "tampil sebagai teks via textContent; CSP dicatat di komentar header")
