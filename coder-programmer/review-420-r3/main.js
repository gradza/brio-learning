// Logika form kirim catatan, fetch mock teruji
async function kirim(judul,isi,fetchFn,ui,url='https://jsonplaceholder.typicode.com/posts'){
 if(!judul.trim()||!isi.trim()){ui.pesan='Kolom tidak boleh kosong';return;}
 ui.tombol='Mengirim...'; ui.nonaktif=true;
 try{
  const res=await fetchFn(url,{method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({title:judul,body:isi,userId:1})});
  if(!res.ok) throw new Error('HTTP '+res.status);
  const d=await res.json(); ui.pesan=`Berhasil! ID catatan: ${d.id} ${d.title}`; ui.form={judul:'',isi:''};
 }catch(e){ ui.pesan='Error: '+e.message; ui.form={judul,isi}; }
 finally{ ui.tombol='Kirim'; ui.nonaktif=false; }
}
(async()=>{
 const ui={form:{}};
 await kirim('Halo','Isi',async()=>({ok:true,json:async()=>({id:101,title:'Halo'})}),ui);
 console.log(ui); console.assert(ui.form.judul==='');
 await kirim('','',null,ui); console.assert(ui.pesan.includes('kosong'));
 await kirim('Halo','Isi',async()=>({ok:false,status:404}),ui,'https://jsonplaceholder.typicode.com/posts-salah');
 console.assert(ui.pesan==='Error: HTTP 404'&&ui.form.judul==='Halo'&&ui.tombol==='Kirim');
 console.log('OK 420 r3 urutan A C B');
})();
