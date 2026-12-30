# State management Flutter disimulasikan: satu sumber kebenaran + listener (setState/notifyListeners)
class CounterStore:
    def __init__(self): self._n=0; self._listeners=[]
    def listen(self, fn): self._listeners.append(fn)
    @property
    def n(self): return self._n
    def increment(self):
        self._n+=1
        for fn in self._listeners: fn(self._n)
seen=[]; s=CounterStore(); s.listen(seen.append)
s.increment(); s.increment(); s.increment()
assert s.n==3 and seen==[1,2,3]
print("PASS review-537-r2 state terpusat + notify", seen)
