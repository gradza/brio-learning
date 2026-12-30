from abc import ABC,abstractmethod
class MetodePembayaran(ABC):
    @abstractmethod
    def proses_pembayaran(self,jumlah): ...
    @staticmethod
    def _validasi(jumlah):
        if jumlah<=0: raise ValueError("jumlah harus positif")
class EWallet(MetodePembayaran):
    def __init__(self,saldo): self.__saldo=saldo
    @property
    def saldo(self): return self.__saldo
    def proses_pembayaran(self,jumlah):
        self._validasi(jumlah)
        if jumlah>self.__saldo: return False
        self.__saldo-=jumlah; return True
class KartuKredit(MetodePembayaran):
    def __init__(self,limit): self.__limit=limit
    @property
    def limit(self): return self.__limit
    def proses_pembayaran(self,jumlah):
        self._validasi(jumlah)
        if jumlah>self.__limit: return False
        self.__limit-=jumlah; return True
class TransferBank(MetodePembayaran):
    ADMIN=2500
    def __init__(self,saldo): self.__saldo=saldo
    @property
    def saldo(self): return self.__saldo
    def proses_pembayaran(self,jumlah):
        self._validasi(jumlah); total=jumlah+self.ADMIN
        if total>self.__saldo: return False
        self.__saldo-=total; return True
class QRIS(MetodePembayaran):
    def __init__(self,saldo): self.__saldo=saldo
    @property
    def saldo(self): return self.__saldo
    def proses_pembayaran(self,jumlah):
        self._validasi(jumlah)
        if jumlah>self.__saldo: return False
        self.__saldo-=jumlah; return True
def checkout(metode,jumlah): return metode.proses_pembayaran(jumlah)
ew,kk,tb,qr=EWallet(100000),KartuKredit(500000),TransferBank(100000),QRIS(50000)
assert checkout(ew,30000) and ew.saldo==70000
assert checkout(kk,200000) and kk.limit==300000
assert checkout(tb,10000) and tb.saldo==87500  # +admin 2500
assert checkout(qr,50000) and qr.saldo==0
assert not checkout(ew,999999) and ew.saldo==70000  # ditolak, saldo utuh
try: checkout(ew,-1); assert False
except ValueError: pass
try: MetodePembayaran(); assert False
except TypeError: pass
print("535 r3 PASS checkout polimorfik 4 metode tanpa isinstance/if jenis")
