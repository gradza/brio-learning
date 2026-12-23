# Review 440 r3 - DompetDigital persis dari soal.


class DompetDigital:
    def __init__(self, saldo_awal=0):
        if saldo_awal < 0:
            raise ValueError("Saldo awal tidak boleh negatif")
        self.saldo = saldo_awal

    def top_up(self, nominal):
        if nominal <= 0:
            raise ValueError("Nominal top up harus positif")
        self.saldo += nominal
        return self.saldo

    def bayar(self, nominal):
        if nominal <= 0:
            raise ValueError("Nominal pembayaran harus positif")
        if nominal > self.saldo:
            raise ValueError("Saldo tidak cukup")
        self.saldo -= nominal
        return self.saldo
