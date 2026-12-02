# L19 R1: simulasi source->sink DOM XSS (tanpa browser: model sink di Python + verifikasi logika).
# Source: location.search / location.hash ; Sink: innerHTML (vuln) vs textContent (fixed)
import html, re
def sink_innerHTML(user_input):
    # innerHTML menafsirkan markup -> <img onerror> akan dieksekusi browser
    return f"<div>{user_input}</div>"
def sink_textContent(user_input):
    return html.escape(user_input)  # diperlakukan sebagai teks, tag tidak dieksekusi
PAYLOAD='<img src=x onerror=alert(1)>'
vuln=sink_innerHTML(PAYLOAD); fixed=sink_textContent(PAYLOAD)
print("VULN innerHTML :", vuln)
print("  -> tag <img onerror> UTUH, browser akan eksekusi onerror => XSS TERBUKTI (model)")
print("FIXED textContent:", fixed)
print("  -> tag ter-escape &lt;img ...&gt;, tidak ada eksekusi")
assert "<img src=x onerror=alert(1)>" in vuln
assert "<img" not in fixed and "&lt;img" in fixed
# Prototype pollution: Object.assign / merge rekursif tanpa guard __proto__
def merge_vuln(dst, src):
    for k,v in src.items():
        if isinstance(v, dict): merge_vuln(dst.setdefault(k,{}), v)
        else: dst[k]=v
    return dst
obj={}
merge_vuln(obj, {"__proto__": {"polluted": True}})
# Dalam Python dict biasa __proto__ hanya key biasa; di JS ini mencemari Object.prototype.
# Buktikan pola: merge tanpa guard menerima key __proto__/constructor/prototype
print("merge menerima __proto__ tanpa guard: POLA RENTAN (di JS -> {}.polluted == true)")
def merge_fixed(dst, src):
    BLOCK={"__proto__","constructor","prototype"}
    for k,v in src.items():
        if k in BLOCK: continue
        if isinstance(v, dict): merge_fixed(dst.setdefault(k,{}), v)
        else: dst[k]=v
    return dst
obj2={}; merge_fixed(obj2, {"__proto__": {"polluted": True}})
assert "__proto__" not in obj2
print("merge_fixed menolak __proto__ -> aman. PASS R1")
