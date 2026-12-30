"""Class, enkapsulasi, pewarisan, polimorfisme."""
class BankAccount:
    def __init__(self, owner, balance=0):
        if balance<0: raise ValueError("saldo awal negatif")
        self.owner=owner; self._balance=balance  # _ = internal, akses lewat method
    @property
    def balance(self): return self._balance
    def deposit(self, amount):
        if amount<=0: raise ValueError("deposit harus positif")
        self._balance+=amount; return self._balance
    def withdraw(self, amount):
        if amount<=0 or amount>self._balance: raise ValueError("penarikan tidak valid")
        self._balance-=amount; return self._balance
    def describe(self): return f"{self.owner}: Rp{self._balance:,}"

class SavingsAccount(BankAccount):
    def __init__(self, owner, balance=0, rate=0.05):
        super().__init__(owner,balance); self.rate=rate
    def apply_interest(self):
        self._balance+=round(self._balance*self.rate); return self._balance
    def describe(self): return super().describe()+f" (bunga {self.rate:.0%})"

if __name__=="__main__":
    a=BankAccount("Ani",100000); a.deposit(50000); assert a.withdraw(30000)==120000
    s=SavingsAccount("Budi",200000); assert s.apply_interest()==210000
    assert "bunga 5%" in s.describe() and "bunga" not in a.describe()  # polimorfisme
    for bad in (lambda:a.withdraw(999999), lambda:a.deposit(0)):
        try: bad(); raise AssertionError("harus ValueError")
        except ValueError: pass
    print("535 OK", a.describe(), "|", s.describe())
