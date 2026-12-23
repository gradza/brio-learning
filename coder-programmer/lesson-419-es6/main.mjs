import {tambah,ringkas,gabung} from "./math.mjs";
import assert from "node:assert";
const siswa={nama:"Brio",nilai:88}; const {nama,...sisa}=siswa;
assert.equal(tambah(2,3),5); assert.equal(nama,"Brio"); assert.deepEqual(sisa,{nilai:88});
assert.equal(ringkas(siswa),"Brio: lulus"); assert.deepEqual(gabung([1],[2,3]),[1,2,3]);
console.log("419 OK arrow+destructuring+module+spread/rest");
