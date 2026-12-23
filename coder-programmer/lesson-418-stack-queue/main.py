from collections import deque
class Editor:
    def __init__(self): self.teks=""; self.undo_stack=[]; self.redo_stack=[]
    def ketik(self,s): self.undo_stack.append(self.teks); self.teks+=s; self.redo_stack.clear()
    def undo(self):
        if self.undo_stack: self.redo_stack.append(self.teks); self.teks=self.undo_stack.pop()
        return self.teks
    def redo(self):
        if self.redo_stack: self.undo_stack.append(self.teks); self.teks=self.redo_stack.pop()
        return self.teks
class AntreanPrinter:
    def __init__(self): self.q=deque()
    def masuk(self,job): self.q.append(job)
    def cetak(self): return self.q.popleft() if self.q else None
if __name__=="__main__":
    e=Editor(); e.ketik("halo"); e.ketik(" dunia")
    assert e.undo()=="halo" and e.redo()=="halo dunia" and e.undo()=="halo"
    p=AntreanPrinter(); [p.masuk(j) for j in ("A","B","C")]
    assert [p.cetak(),p.cetak(),p.cetak(),p.cetak()]==["A","B","C",None]
    print("418 OK stack=LIFO undo, queue=FIFO printer")
