export const hitungRataRata = ({ nilai: { tugas: nilaiTugas, kuis: nilaiKuis, proyek: nilaiProyek } }) =>
  (nilaiTugas + nilaiKuis + nilaiProyek) / 3;

export const ambilPesertaLulus = (peserta, batas = 75) =>
  peserta.filter((p) => hitungRataRata(p) >= batas)
    .map(({ nama, jalur, ...sisa }) => ({ nama, jalur, id: sisa.id, rataRata: hitungRataRata({ nilai: sisa.nilai }) }));

export const buatRingkasan = ({ peserta, batas = 75 }) => {
  const perJalur = peserta.reduce((acc, { jalur }) => ({ ...acc, [jalur]: (acc[jalur] ?? 0) + 1 }), {});
  return { batas, lulus: ambilPesertaLulus(peserta, batas).length, perJalur };
};
