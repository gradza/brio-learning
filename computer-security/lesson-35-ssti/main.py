"""SSTI: deteksi {{7*7}}, bedakan engine, dan pencegahan template statis (simulasi lokal aman)."""
import html, re

# Simulasi engine rentan vs aman TANPA eval: hanya aritmetika {{a*b}} / {{a*'b'}} dikenali.
def render_vulnerable(tpl: str) -> str:
    def sub(m):
        expr = m.group(1).strip()
        mm = re.fullmatch(r"(\d+)\s*\*\s*(\d+)", expr)
        if mm: return str(int(mm.group(1)) * int(mm.group(2)))       # Jinja2 & Twig: 49
        mm = re.fullmatch(r"(\d+)\s*\*\s*'(\d+)'", expr)
        if mm: return mm.group(2) * int(mm.group(1))                  # Jinja2: '7777777'
        return "[objek-internal-terekspos]" if "__" in expr or "config" in expr else m.group(0)
    return re.sub(r"\{\{(.*?)\}\}", sub, tpl)

def render_safe(name: str) -> str:  # template statis, input hanya data + escape
    return f"<h1>Halo {html.escape(name)}</h1>"

def classify(payload: str, response: str) -> str:
    if payload == "{{7*7}}" and "49" in response: return "SSTI terkonfirmasi (ekspresi dievaluasi server)"
    if payload == "{{7*'7'}}" and "7777777" in response: return "Jinja2 (Python)"
    if payload == "{{7*'7'}}" and response.strip() == "49": return "Twig (PHP)"
    if payload in response: return "refleksi biasa / kemungkinan XSS, bukan SSTI"
    return "tidak konklusif: coba sintaks engine lain ${7*7} #{7*7} *{7*7}"

# Ronde 1: deteksi klasik
assert render_vulnerable("Halo {{7*7}}") == "Halo 49"
assert classify("{{7*7}}", "49").startswith("SSTI")

# Ronde 2: bedakan engine dari {{7*'7'}}
assert classify("{{7*'7'}}", render_vulnerable("{{7*'7'}}")) == "Jinja2 (Python)"
assert classify("{{7*'7'}}", "49") == "Twig (PHP)"
assert classify("{{7*7}}", "{{7*7}}").startswith("refleksi")

# Ronde 3: pencegahan — payload yang sama jadi teks mati di template statis
out = render_safe("{{7*7}}<script>alert(1)</script>")
assert "49" not in out and "<script>" not in out and "{{7*7}}" in out
# Eskalasi (config.__class__...os.popen) hanya dicatat konsepnya; tidak dieksekusi di sini.
assert render_vulnerable("{{ config.__class__ }}") == "[objek-internal-terekspos]"
print("35 SSTI: deteksi 49, bedakan Jinja2/Twig, template statis menetralkan payload OK")
