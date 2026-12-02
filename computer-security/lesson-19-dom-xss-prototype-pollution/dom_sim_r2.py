# L19 R2: source BARU location.hash + sink document.write, payload BARU svg onload; fix DOMPurify-analog (escape)
import html
def sink_write(x): return f"<div>{x}</div>"  # document.write ~ innerHTML
def sink_safe(x): return html.escape(x)
P2='<svg onload=alert(2)>'
print("hash-source payload:", P2)
print("document.write vuln:", sink_write(P2), "-> <svg onload> utuh = EKSEKUSI")
print("safe:", sink_safe(P2))
assert "<svg onload=alert(2)>" in sink_write(P2) and "<svg" not in sink_safe(P2)
# Pollution varian 2: JSON.parse + merge via constructor.prototype
BLOCK={"__proto__","constructor","prototype"}
def safe_merge(dst,src):
    for k,v in src.items():
        if k in BLOCK: return False
    return True
print("constructor.prototype diblokir:", not safe_merge({}, {"constructor":{"prototype":{"x":1}}}))
assert not safe_merge({}, {"constructor":{"prototype":{"x":1}}})
print("PASS R2")
