const assert=require('node:assert'); const http=require('node:http');
function validasiProduk(b){
  if(!b||typeof b!=='object')return 'Body harus objek JSON';
  if(typeof b.nama!=='string'||b.nama.trim().length<3||b.nama.trim().length>50)return 'Nama harus string 3-50 karakter';
  if(typeof b.harga!=='number'||!Number.isFinite(b.harga)||b.harga<=0)return 'Harga harus angka > 0';
  return null;
}
const server=http.createServer((req,res)=>{
  let raw='';req.on('data',c=>raw+=c);req.on('end',()=>{
    const send=(s,o)=>{res.writeHead(s,{'Content-Type':'application/json'});res.end(JSON.stringify(o));};
    if(req.method!=='POST'||req.url!=='/produk')return send(404,{error:'Tidak ditemukan'});
    let body;try{body=JSON.parse(raw||'{}');}catch{return send(400,{error:'JSON tidak valid'});}
    const err=validasiProduk(body);
    if(err)return send(400,{error:err});
    send(201,{pesan:'Produk diterima',nama:body.nama.trim(),harga:body.harga});
  });
});
server.listen(0,'127.0.0.1',async()=>{
  const url=`http://127.0.0.1:${server.address().port}/produk`;
  const post=async(b)=>{const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});return[r.status,await r.json()];};
  let [s1,b1]=await post({nama:'Kopi',harga:18000}); assert.strictEqual(s1,201);
  let [s2,b2]=await post({nama:'Kopi',harga:-5});    assert.strictEqual(s2,400); assert.match(b2.error,/Harga/);
  let [s3,b3]=await post({nama:'',harga:1000});      assert.strictEqual(s3,400); assert.match(b3.error,/Nama/);
  let [s4]=await post({nama:'Teh',harga:'murah'});   assert.strictEqual(s4,400);
  console.log(`565 PASS benar=${s1} harga-negatif=${s2} nama-kosong=${s3} harga-string=${s4}`);
  server.close();
});
