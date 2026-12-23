// Hanya simpan/baca daftar ID dari localStorage; tidak menentukan aturan favorit.
export function createLocalStorageAdapter(ls) {
  return {
    baca: () => JSON.parse(ls.getItem("favorit") || "[]"),
    simpan: (ids) => ls.setItem("favorit", JSON.stringify(ids)),
  };
}
export function createMemoryStorage() {
  let data = [];
  return { baca: () => [...data], simpan: (ids) => { data = [...ids]; } };
}
