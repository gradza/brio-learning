// Lapisan format murni: tanpa DOM, tanpa fetch.
export function rupiah(n) {
  return "Rp" + n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}
