import http from "node:http"; import assert from "node:assert";
const server=http.createServer((req,res)=>{
  if(req.url==="/ok"){res.writeHead(200,{"content-type":"application/json"});res.end(JSON.stringify({id:3,nama:"Clementine"}));}
  else{res.writeHead(404);res.end("tidak ada");}
});
await new Promise(r=>server.listen(0,r));
const base=`http://127.0.0.1:${server.address().port}`;
async function ambil(path){
  const res=await fetch(base+path);
  if(!res.ok) throw new Error("HTTP "+res.status);
  return res.json();
}
try{
  const data=await ambil("/ok"); assert.equal(data.nama,"Clementine");
  await assert.rejects(()=>ambil("/hilang"),/HTTP 404/);
  console.log("420 OK fetch async/await + cek res.ok (server lokal nyata)",data);
} finally { server.close(); }
