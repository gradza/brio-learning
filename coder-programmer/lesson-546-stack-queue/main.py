class Stack:
    def __init__(self): self._d=[]
    def push(self,x): self._d.append(x)
    def pop(self): return self._d.pop() if self._d else None
    def peek(self): return self._d[-1] if self._d else None
    def __len__(self): return len(self._d)
class Queue:
    def __init__(self): self._d=[]; self._head=0
    def enqueue(self,x): self._d.append(x)
    def dequeue(self):
        if self.size==0: return None
        v=self._d[self._head]; self._head+=1
        if self._head>64 and self._head*2>=len(self._d):  # kompaksi sesekali
            self._d=self._d[self._head:]; self._head=0
        return v
    @property
    def size(self): return len(self._d)-self._head
class Editor:
    def __init__(self): self.teks=""; self.undo_stack=Stack(); self.redo_stack=Stack()
    def ketik(self,s):
        self.undo_stack.push(self.teks); self.redo_stack=Stack(); self.teks+=s
    def undo(self):
        if len(self.undo_stack)==0: return
        self.redo_stack.push(self.teks); self.teks=self.undo_stack.pop()
    def redo(self):
        if len(self.redo_stack)==0: return
        self.undo_stack.push(self.teks); self.teks=self.redo_stack.pop()
if __name__=="__main__":
    e=Editor(); e.ketik("Halo"); e.ketik(" dunia"); assert e.teks=="Halo dunia"
    e.undo(); assert e.teks=="Halo"; e.undo(); assert e.teks==""
    e.redo(); assert e.teks=="Halo"; e.ketik("!"); assert e.teks=="Halo!"
    e.redo(); assert e.teks=="Halo!"  # redo dibersihkan aksi baru
    q=Queue(); [q.enqueue(x) for x in "ABC"]
    assert [q.dequeue(),q.dequeue(),q.size]==["A","B",1]
    s=Stack(); s.push(1); s.push(2); assert s.peek()==2 and s.pop()==2 and s.pop()==1
    print("546 OK undo/redo + FIFO")
