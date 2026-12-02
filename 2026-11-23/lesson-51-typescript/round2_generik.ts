function pertama<T>(arr: T[]): T | undefined { return arr[0]; }
type Hasil<T> = { ok: true; data: T } | { ok: false; error: string };
function bagi(a: number, b: number): Hasil<number> {
  return b === 0 ? { ok: false, error: "bagi nol" } : { ok: true, data: a / b };
}
const r1 = bagi(10, 2); const r2 = bagi(5, 0);
if (!r1.ok || r1.data !== 5) throw new Error("bagi ok salah");
if (r2.ok || r2.error !== "bagi nol") throw new Error("bagi nol salah");
if (pertama([7, 8, 9]) !== 7 || pertama<string>([]) !== undefined) throw new Error("generik salah");
type Status = "idle" | "loading" | "sukses" | "gagal";
const s: Status = "sukses";
console.log("L51R2 bagi 10/2 =", (r1 as {data:number}).data, "| bagi 5/0 error =", (r2 as {error:string}).error, "| status =", s);
console.log("L51R2 PASS");
