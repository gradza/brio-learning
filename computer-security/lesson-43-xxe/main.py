"""XXE: parser rentan (simulasi) vs parser aman menolak DTD/entitas eksternal (lab lokal)."""
import re
import xml.etree.ElementTree as ET

def vulnerable_parse(xml: str, fake_fs: dict) -> str:
    """Simulasi parser lama: entitas SYSTEM diganti isi 'file' dari dict lab, bukan FS nyata."""
    m = re.search(r'<!ENTITY\s+(\w+)\s+SYSTEM\s+"file://([^"]+)">', xml)
    if m:
        xml = xml.replace(f"&{m.group(1)};", fake_fs.get(m.group(2), ""))
    m2 = re.search(r'<!ENTITY\s+(\w+)\s+"([^"]*)">', xml)
    if m2:
        xml = xml.replace(f"&{m2.group(1)};", m2.group(2))
    return ET.fromstring(re.sub(r"<!DOCTYPE.*?\]>", "", xml, flags=re.S)).findtext("data") or ""

def safe_parse(xml: str) -> str:
    if re.search(r"<!DOCTYPE|<!ENTITY", xml, re.I):
        raise ValueError("DTD/entitas ditolak: pencegahan utama XXE")
    if len(xml) > 100_000:
        raise ValueError("dokumen terlalu besar")
    return ET.fromstring(xml).findtext("data") or ""

FAKE = {"/etc/hostname": "lab-host", "/etc/passwd": "root:*:0:0:lab"}
internal = '<?xml version="1.0"?><!DOCTYPE r [<!ENTITY x "halo">]><r><data>&x;</data></r>'
external = '<?xml version="1.0"?><!DOCTYPE r [<!ENTITY x SYSTEM "file:///etc/hostname">]><r><data>&x;</data></r>'
# Ronde 1: entitas internal ter-expand = sinyal parser memproses DTD
assert vulnerable_parse(internal, FAKE) == "halo"
# Ronde 2: entitas eksternal membaca 'file' lab (dampak); parser aman menolak keduanya
assert vulnerable_parse(external, FAKE) == "lab-host"
for payload in (internal, external):
    try:
        safe_parse(payload); raise AssertionError("harusnya ditolak")
    except ValueError:
        pass
# Ronde 3: XML bersih tetap jalan; Billion-Laughs-style DTD bersarang juga ditolak sebelum expand
assert safe_parse("<r><data>bersih</data></r>") == "bersih"
laughs = '<!DOCTYPE r [<!ENTITY a "xxxxxxxxxx"><!ENTITY b "&a;&a;&a;">]><r><data>&b;</data></r>'
try:
    safe_parse(laughs); raise AssertionError("harusnya ditolak")
except ValueError:
    pass
print("43 xxe: expand internal/eksternal terbukti di simulasi, parser aman menolak DTD OK")
