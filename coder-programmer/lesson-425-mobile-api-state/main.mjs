import assert from "node:assert";
// Mesin keadaan layar mobile: idle -> loading -> success|empty|error, error bisa retry
function reducer(state,aksi){
  switch(aksi.type){
    case "MULAI": return {status:"loading",data:null,error:null};
    case "SUKSES": return aksi.data.length?{status:"success",data:aksi.data,error:null}
                                           :{status:"empty",data:[],error:null};
    case "GAGAL": return {status:"error",data:null,error:aksi.error};
    default: return state;
  }
}
async function muat(fetcher,dispatch){
  dispatch({type:"MULAI"});
  try{ dispatch({type:"SUKSES",data:await fetcher()}); }
  catch(e){ dispatch({type:"GAGAL",error:e.message}); }
}
let s={status:"idle"}; const d=a=>{s=reducer(s,a);};
await muat(async()=>[{id:1}],d); assert.equal(s.status,"success");
await muat(async()=>[],d); assert.equal(s.status,"empty");
await muat(async()=>{throw new Error("offline");},d);
assert.equal(s.status,"error"); assert.equal(s.error,"offline");
await muat(async()=>[{id:2}],d); assert.equal(s.status,"success"); // retry sesudah error
console.log("425 OK state loading/success/empty/error+retry teruji");
