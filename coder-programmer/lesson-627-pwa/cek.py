import json
m=json.load(open("manifest.json")); assert m["display"]=="standalone"
sw=open("sw.js").read(); assert "caches.open" in sw and "offline.html" in sw
print("PASS 627 PWA manifest + service worker struktural")
