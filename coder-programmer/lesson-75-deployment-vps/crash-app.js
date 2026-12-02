let n=0; require('http').createServer((q,s)=>{s.end('ok '+ ++n)}).listen(3001);
   setTimeout(()=>{ console.log('CRASH simulasi'); process.exit(1); }, 1500);