"""Tiga pola yang paling sering muncul: Factory, Strategy, Observer."""
# Factory: pemanggil minta objek by nama, tak perlu tahu class konkretnya
class EmailNotifier:
    def send(self,msg): return f"email: {msg}"
class SmsNotifier:
    def send(self,msg): return f"sms: {msg}"
def notifier_factory(kind):
    table={"email":EmailNotifier,"sms":SmsNotifier}
    if kind not in table: raise ValueError(kind)
    return table[kind]()
# Strategy: algoritma bisa ditukar saat runtime
def checkout(amount, discount_strategy): return amount-discount_strategy(amount)
no_discount=lambda a:0
member_discount=lambda a:a//10
# Observer: subjek memberi tahu semua pendengar saat berubah
class PriceFeed:
    def __init__(self): self._observers=[]
    def subscribe(self,fn): self._observers.append(fn)
    def publish(self,price):
        for fn in self._observers: fn(price)
if __name__=="__main__":
    assert notifier_factory("email").send("halo")=="email: halo"
    assert notifier_factory("sms").send("halo")=="sms: halo"
    assert checkout(100000,no_discount)==100000 and checkout(100000,member_discount)==90000
    seen=[]; feed=PriceFeed(); feed.subscribe(seen.append); feed.subscribe(lambda p: seen.append(p*2))
    feed.publish(50); assert seen==[50,100]
    try: notifier_factory("merpati"); raise AssertionError("harus ValueError")
    except ValueError: pass
    print("544 OK Factory/Strategy/Observer")
