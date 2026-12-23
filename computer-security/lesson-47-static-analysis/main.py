"""Analisis statis: arsenal grep pola berbahaya + triase true/false positive (kode lab lokal)."""
import re
PATTERNS = {
    "delegatecall": r"\.delegatecall\(", "tx.origin": r"tx\.origin",
    "selfdestruct": r"selfdestruct\(", "call-value": r"\.call\{value:",
    "unchecked": r"\bunchecked\s*\{", "timestamp": r"block\.timestamp",
}
SAMPLE = """
contract VaultLab {
    address public owner;
    function withdraw() external {           // TANPA modifier: kandidat true positive
        (bool ok,) = msg.sender.call{value: address(this).balance}("");
        require(ok);
    }
    function setOwner(address o) external onlyOwner {
        require(tx.origin == owner);          // tx.origin: tetap pola berbahaya
        owner = o;
    }
    function price() external view returns (uint) {
        return block.timestamp;               // informasional, bukan sumber acak di sini
    }
    // contoh di komentar: selfdestruct(x) dan a.delegatecall(b) jangan dihitung
}
"""
def scan(src: str):
    code = re.sub(r"//.*", "", src)           # komentar dibuang: kurangi false positive
    return {name: len(re.findall(pat, code)) for name, pat in PATTERNS.items()}

def triage(src: str) -> dict:
    hits = scan(src)
    verdict = {}
    if hits["call-value"]:
        guarded = "onlyOwner" in src.split("function withdraw")[1].split("{")[0]
        verdict["withdraw call-value"] = "false positive" if guarded else "TRUE POSITIVE: tanpa access control"
    if hits["tx.origin"]: verdict["tx.origin"] = "TRUE POSITIVE: phishing bisa lolos onlyOwner"
    if hits["timestamp"]: verdict["block.timestamp"] = "informasional: bukan randomness"
    return verdict

# Ronde 1: grep menemukan pola nyata, komentar tidak ikut terhitung
h = scan(SAMPLE)
assert h["call-value"] == 1 and h["tx.origin"] == 1 and h["timestamp"] == 1
assert h["selfdestruct"] == 0 and h["delegatecall"] == 0
# Ronde 2: triase manual membedakan true positive vs informasional (alat tak paham maksud bisnis)
v = triage(SAMPLE)
assert v["withdraw call-value"].startswith("TRUE") and v["block.timestamp"].startswith("informasional")
# Ronde 3: sesudah perbaikan (onlyOwner di withdraw + tx.origin dibuang) temuan kritis hilang
fixed = SAMPLE.replace("function withdraw() external {", "function withdraw() external onlyOwner {") \
              .replace("require(tx.origin == owner);", "require(msg.sender == owner);")
v2 = triage(fixed)
assert v2["withdraw call-value"] == "false positive" and "tx.origin" not in v2
print("47 static-analysis: grep pola + buang komentar + triase TP/FP/informasional OK")
