import asyncio, json
class Resp:
    def __init__(self,status,body): self.status=status; self._body=body
    @property
    def ok(self): return 200 <= self.status < 300
    def json(self): return json.loads(self._body)
# Transport palsu meniru fetch: reject HANYA gagal jaringan; 404/500 tetap resolve.
async def fake_fetch(url, mode):
    await asyncio.sleep(0)
    if mode=="network": raise ConnectionError("jaringan putus")
    if mode=="404": return Resp(404,'{"error":"not found"}')
    if mode=="empty": return Resp(200,"[]")
    return Resp(200,'[{"title":"Halo"},{"title":"Dunia"}]')
async def muat(mode):
    state={"status":"loading","data":[],"pesan":"Loading..."}
    try:
        res=await fake_fetch("https://jsonplaceholder.typicode.com/posts",mode)
        if not res.ok: raise RuntimeError(f"HTTP {res.status}")
        data=res.json()
        state.update(status="sukses" if data else "kosong", data=data,
                     pesan="" if data else "Tidak ada data")
    except Exception as e:
        state.update(status="error", pesan=f"Gagal memuat. Coba Lagi. ({e})")
    return state
async def main():
    assert (await muat("ok"))["data"][0]["title"]=="Halo"
    assert (await muat("empty"))["status"]=="kosong"
    assert "HTTP 404" in (await muat("404"))["pesan"]
    assert (await muat("network"))["status"]=="error"
    print("548 OK loading/sukses/kosong/error")
if __name__=="__main__": asyncio.run(main())
