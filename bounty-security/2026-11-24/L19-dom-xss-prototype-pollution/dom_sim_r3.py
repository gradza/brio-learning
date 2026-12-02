# L19 R3: sink ketiga: jQuery-like .html() vs .text(); payload ketiga: <details open ontoggle>
import html
def html_sink(x): return x
def text_sink(x): return html.escape(x)
P3='<details open ontoggle=alert(3)>x</details>'
assert html_sink(P3)==P3  # dieksekusi
assert "&lt;details" in text_sink(P3)
print("P3 .html():", html_sink(P3), "-> EKSEKUSI")
print("P3 .text():", text_sink(P3), "-> aman")
# Pollution R3: deep merge 3 level dengan guard di tiap level
def deep_merge(dst, src, depth=0):
    BLOCK={"__proto__","constructor","prototype"}
    for k,v in src.items():
        if k in BLOCK: continue
        if isinstance(v,dict): deep_merge(dst.setdefault(k,{}), v, depth+1)
        else: dst[k]=v
    return dst
d={}; deep_merge(d, {"a":{"b":{"__proto__":{"p":1}}}})
assert "__proto__" not in d["a"]["b"]
print("deep merge guard tiap level OK. PASS R3")
