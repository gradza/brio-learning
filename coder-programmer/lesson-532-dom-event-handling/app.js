// Logika murni dipisah dari DOM agar bisa diuji di Node; bagian DOM hanya jalan di browser.
function nextCount(count, step) { return count + step; }
function label(count) { return count === 1 ? "1 klik" : count + " klik"; }
if (typeof document !== "undefined") {
  let count = 0;
  const out = document.querySelector("#out");
  document.querySelector("#btn").addEventListener("click", () => {
    count = nextCount(count, 1);
    out.textContent = label(count);
  });
}
if (typeof module !== "undefined") module.exports = { nextCount, label };
