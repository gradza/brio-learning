// L48 Review 2 — 'Kalkulator Ongkir': logika tarif.
// Tarif: dasar Rp10.000 + Rp2.000/kg + Rp500/km; ekspres x2, reguler x1.
// Batas: berat 0 kg boleh (hanya dasar + jarak); berat > 20 kg ditolak;
// jarak > 100 km ditolak; layanan tidak dikenal ditolak.
const TARIF_DASAR = 10000;
const TARIF_PER_KG = 2000;
const TARIF_PER_KM = 500;
const BATAS_BERAT_KG = 20;
const BATAS_JARAK_KM = 100;
const PENGALI = { reguler: 1, ekspres: 2 };

function hitungOngkir(berat, jarak, layanan) {
  if (typeof berat !== 'number' || berat < 0) throw new Error('Berat tidak valid');
  if (typeof jarak !== 'number' || jarak < 0) throw new Error('Jarak tidak valid');
  if (berat > BATAS_BERAT_KG) throw new Error(`Berat melebihi batas ${BATAS_BERAT_KG} kg`);
  if (jarak > BATAS_JARAK_KM) throw new Error(`Jarak melebihi batas ${BATAS_JARAK_KM} km`);
  if (!Object.prototype.hasOwnProperty.call(PENGALI, layanan)) {
    throw new Error(`Layanan tidak dikenal: ${layanan}`);
  }
  return (TARIF_DASAR + TARIF_PER_KG * berat + TARIF_PER_KM * jarak) * PENGALI[layanan];
}

module.exports = { hitungOngkir, TARIF_DASAR, TARIF_PER_KG, TARIF_PER_KM, BATAS_BERAT_KG, BATAS_JARAK_KM };
