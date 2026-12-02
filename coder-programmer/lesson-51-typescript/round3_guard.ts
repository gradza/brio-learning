interface Kucing { jenis: "kucing"; meong(): string }
interface Anjing { jenis: "anjing"; gonggong(): string }
type Hewan = Kucing | Anjing;
function suara(h: Hewan): string { return h.jenis === "kucing" ? h.meong() : h.gonggong(); }
function isKucing(h: Hewan): h is Kucing { return h.jenis === "kucing"; }
const hewan: Hewan[] = [{ jenis: "kucing", meong: () => "meong" }, { jenis: "anjing", gonggong: () => "guk" }];
if (suara(hewan[0]) !== "meong" || suara(hewan[1]) !== "guk") throw new Error("guard salah");
if (!isKucing(hewan[0]) || isKucing(hewan[1])) throw new Error("isKucing salah");
interface User { id: number; nama: string; email: string }
type UserUpdate = Partial<User>;
const upd: UserUpdate = { nama: "Brio Baru" };
type UserPublik = Pick<User, "id" | "nama">;
const pub: UserPublik = { id: 1, nama: "Brio" };
console.log("L51R3 suara =", hewan.map(suara).join(","), "| update =", JSON.stringify(upd), "| publik =", JSON.stringify(pub));
console.log("L51R3 PASS");
