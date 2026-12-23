// Hanya props aktif + onToggle; tidak membaca localStorage.
export function TombolFavorit({ aktif, onToggle }) {
  return `<button aria-pressed="${aktif}" data-aktif="${aktif}">${aktif ? "★" : "☆"}</button>`;
}
