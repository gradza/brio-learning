"""500: peta features/shared + klasifikasi state, berkas nyata dibuat."""
import pathlib
HERE = pathlib.Path(__file__).parent
struktur = {
 "features/checkout/CheckoutPage.jsx": "export default function CheckoutPage(){return null;}",
 "features/checkout/api.js": "export const ambilKeranjang=()=>fetch('/api/keranjang');",
 "features/checkout/useKeranjang.js": "export function useKeranjang(){/* query cache */}",
 "features/auth/LoginPage.jsx": "export default function LoginPage(){return null;}",
 "shared/ui/Button.jsx": "export function Button(p){return null;}",
 "shared/lib/format.js": "export const rupiah=n=>'Rp'+n.toLocaleString('id-ID');",
}
for rel, isi in struktur.items():
    p = HERE/"src"/rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(isi+"\n")
state = [
 ("daftar produk dari API", "server state", "cache query + refetch, jangan salin ke global store"),
 ("kata kunci pencarian di URL ?q=", "URL state", "dapat dibagikan/di-bookmark"),
 ("isi form alamat checkout", "form state", "lokal di form sampai submit"),
 ("modal keranjang terbuka", "UI state", "lokal komponen"),
 ("token sesi", "server/auth state", "cookie httpOnly, bukan global store JS"),
]
baris = ["# 500 peta fitur + klasifikasi state", "", "Struktur: features/checkout,",
         "features/auth, shared/ui, shared/lib (berkas nyata di src/).", "",
         "| State | Jenis | Alasan |", "|---|---|---|"]
for nama, jenis, alasan in state:
    baris.append(f"| {nama} | {jenis} | {alasan} |")
    print(nama, "->", jenis)
assert {s[1] for s in state} == {"server state","URL state","form state","UI state","server/auth state"}
(HERE/"peta-state.md").write_text("\n".join(baris)+"\n")
print("500 OK")
