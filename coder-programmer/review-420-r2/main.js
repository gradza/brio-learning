// Logika halaman cari profil, fetch disuntik agar teruji tanpa jaringan
async function cari(id,fetchFn,ui){
 if(!id||!Number.isInteger(Number(id))||Number(id)<=0){ui.pesan='ID tidak valid';return;}
 ui.tombol='Mencari...'; ui.nonaktif=true;
 try{
  const res=await fetchFn(`https://jsonplaceholder.typicode.com/users/${id}`);
  if(res.status===404){ui.pesan='Pengguna tidak ditemukan';return;}
  if(!res.ok) throw new Error('HTTP '+res.status);
  const d=await res.json();
  ui.pesan=`${d.name} ${d.email} ${d.address.city} ${d.company.name}`;
 }catch(e){ ui.pesan='Error jaringan: '+e.message; }
 finally{ ui.tombol='Cari'; ui.nonaktif=false; }
}
(async()=>{
 const ui={};
 await cari('',null,ui); console.assert(ui.pesan==='ID tidak valid');
 await cari(1,async()=>({ok:true,status:200,json:async()=>({name:'Leanne',email:'[EMAIL-REDACTED]',address:{city:'Gwenborough'},company:{name:'Romaguera'}})}),ui);
 console.log(ui); console.assert(ui.tombol==='Cari'&&!ui.nonaktif);
 await cari(999,async()=>({ok:false,status:404}),ui); console.assert(ui.pesan==='Pengguna tidak ditemukan');
 await cari(1,async()=>{throw new Error('offline')},ui); console.assert(ui.pesan.startsWith('Error jaringan'));
 console.log('OK 420 r2 (fetch mock, bukan jaringan nyata)');
})();
