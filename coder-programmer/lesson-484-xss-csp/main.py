"""484 XSS/CSP: escaping + sanitizer simulasi + parser CSP sederhana."""
import html, pathlib, re
page = (pathlib.Path(__file__).parent / "index.html").read_text()
assert "textContent" in page and "innerHTML" not in page
assert "Content-Security-Policy" in page

def render_comment(text):
    # padanan textContent di sisi server: escape semua karakter HTML berbahaya
    return "<li>" + html.escape(text, quote=True) + "</li>"

payloads = [
    "<img src=x onerror=alert(1)>",
    "<script>alert('xss')</script>",
    '"><svg onload=alert(1)>',
    "biasa & <b>tebal</b>",
]
for p in payloads:
    out = render_comment(p)
    assert "<img" not in out and "<script" not in out and "<svg" not in out, out
    assert "onerror=alert(1)>" not in out.replace("&gt;", ">") or "&lt;" in out
print("payload -> output escaped:")
for p in payloads: print(" ", p, "=>", render_comment(p))
assert render_comment(payloads[0]) == "<li>&lt;img src=x onerror=alert(1)&gt;</li>"

# parser CSP sederhana: direktif -> daftar sumber; validasi kebijakan contoh
def parse_csp(header):
    policy = {}
    for part in header.split(";"):
        tokens = part.strip().split()
        if tokens: policy[tokens[0]] = tokens[1:]
    return policy
csp = parse_csp("default-src 'self'; script-src 'self'; img-src 'self' data:; "
                "object-src 'none'; base-uri 'self'")
assert csp["script-src"] == ["'self'"] and csp["object-src"] == ["'none'"]
assert "'unsafe-inline'" not in str(csp) and "*" not in str(csp.values())
# script inline pihak ketiga / eval harus tertolak oleh kebijakan ini
def script_allowed(src, policy):
    return src == "'self'" and "'self'" in policy.get("script-src", [])
assert script_allowed("'self'", csp) and not script_allowed("https://jahat.example", csp)
print(f"CSP terparse: {csp}")
print("OK 484 payload XSS ter-escape (textContent), CSP ketat terparse & menolak script asing")
