export const tambahBuku=(daftar,bukuBaru)=>[...daftar,bukuBaru];
export const perbaruiStok=(buku,stokBaru)=>({...buku,stok:stokBaru});
export const ringkasBuku=({judul,penulis,stok=0,kategori:{nama:kategori,rak}})=>`${judul} oleh ${penulis} stok ${stok} [${kategori}/${rak}]`;
export const hitungTotalStok=(...buku)=>buku.reduce((a,b)=>a+b.stok,0);
