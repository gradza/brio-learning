import { widget } from './features/dashboard/index.js'; // lewat public API
import { authLabel } from './features/auth/index.js';

console.log(widget(), authLabel());

// Lazy/dynamic import komponen berat + fallback saat memuat/gagal.
export async function showChart(el) {
  el.textContent = 'Memuat chart...'; // fallback loading
  try {
    const { default: HeavyChart } = await import('./features/dashboard/internal/HeavyChart.js');
    el.textContent = HeavyChart();
  } catch {
    el.textContent = 'Chart gagal dimuat.'; // fallback error
  }
}
