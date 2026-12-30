export const hitungRataRata = ({ nilai: { matematika, bahasa, ipa } }) =>
  (matematika + bahasa + ipa) / 3;

export const buatRingkasan = ({ nama: namaSiswa, kelas: { namaKelas, wali = "belum ditentukan" } }) =>
  `${namaSiswa} (${namaKelas}, wali: ${wali})`;

// implicit return object wajib tanda kurung
export const ringkasObjek = (siswa) => ({ nama: siswa.nama, rataRata: hitungRataRata(siswa) });
