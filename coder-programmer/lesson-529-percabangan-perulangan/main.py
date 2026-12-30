"""Percabangan memilih jalur; perulangan mengulang kerja sampai syarat berhenti."""

def grade(score):
    if not 0 <= score <= 100: raise ValueError("score 0..100")
    if score >= 90: return "A"
    elif score >= 80: return "B"
    elif score >= 70: return "C"
    elif score >= 60: return "D"
    else: return "E"

def fizzbuzz(n):
    out=[]
    for i in range(1,n+1):
        if i%15==0: out.append("FizzBuzz")
        elif i%3==0: out.append("Fizz")
        elif i%5==0: out.append("Buzz")
        else: out.append(str(i))
    return out

def collatz_steps(n):
    if n<=0: raise ValueError("n positif")
    steps=0
    while n!=1:
        n = n//2 if n%2==0 else 3*n+1
        steps+=1
        if steps>10000: raise RuntimeError("tidak konvergen")
    return steps

def first_over(values, threshold):
    for v in values:          # break lewat return saat ketemu
        if v>threshold: return v
    return None

if __name__=="__main__":
    assert [grade(s) for s in (95,85,75,65,10)]==["A","B","C","D","E"]
    assert fizzbuzz(15)[-1]=="FizzBuzz" and fizzbuzz(5)==["1","2","Fizz","4","Buzz"]
    assert collatz_steps(1)==0 and collatz_steps(6)==8
    assert first_over([1,4,9,2],5)==9 and first_over([1,2],5) is None
    try: grade(101); raise AssertionError("harus ValueError")
    except ValueError: pass
    print("529 OK grade/fizzbuzz/collatz/first_over")
