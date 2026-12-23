export const tambah=(a,b)=>a+b;
export const ringkas=({nama,nilai=0})=>`${nama}: ${nilai>=70?"lulus":"remedial"}`;
export const gabung=(...daftar)=>daftar.flat();
