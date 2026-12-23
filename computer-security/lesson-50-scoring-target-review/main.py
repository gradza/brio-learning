"""Ronde 2+3 id50: Scoring Target.
Ronde2: scorecard berbobot program bounty. Ronde3: analisis sensitivitas
(ubah bobot -> peringkat berubah?) + filter keras (scope/fee/respons)."""

WEIGHTS={"scope_breadth":0.25,"payout":0.25,"response_speed":0.20,
         "competition_low":0.15,"tech_fit":0.15}  # semua skor 0..10
assert abs(sum(WEIGHTS.values())-1.0)<1e-9

def score(p,weights=WEIGHTS):
    return round(sum(p[k]*w for k,w in weights.items()),3)

def hard_filter(p):
    """Filter keras sebelum scoring: gagal satu = coret, seberapa pun skornya."""
    reasons=[]
    if not p["in_scope_assets"]: reasons.append("tidak ada aset in-scope")
    if p["avg_first_response_days"]>30: reasons.append("respons >30 hari")
    if p["safe_harbor"] is False: reasons.append("tanpa safe harbor")
    return reasons

PROGRAMS=[
 dict(name="AlphaWeb",scope_breadth=8,payout=7,response_speed=9,competition_low=4,tech_fit=9,
      in_scope_assets=12,avg_first_response_days=2,safe_harbor=True),
 dict(name="BetaAPI",scope_breadth=5,payout=9,response_speed=6,competition_low=7,tech_fit=8,
      in_scope_assets=3,avg_first_response_days=5,safe_harbor=True),
 dict(name="GammaOld",scope_breadth=9,payout=10,response_speed=2,competition_low=9,tech_fit=6,
      in_scope_assets=20,avg_first_response_days=45,safe_harbor=True),
 dict(name="DeltaNoHarbor",scope_breadth=10,payout=10,response_speed=10,competition_low=10,tech_fit=10,
      in_scope_assets=5,avg_first_response_days=1,safe_harbor=False),
]

if __name__=="__main__":
    kept=[]
    for p in PROGRAMS:
        r=hard_filter(p)
        print(f"{p['name']:14} skor={score(p):.2f} {'CORET: '+', '.join(r) if r else 'lolos'}")
        if not r: kept.append(p)
    ranked=sorted(kept,key=score,reverse=True)
    assert [p["name"] for p in ranked]==["AlphaWeb","BetaAPI"], ranked
    assert score(PROGRAMS[0])==7.50 and score(PROGRAMS[1])==6.95
    # Ronde 3 sensitivitas: bobot payout dominan -> BetaAPI menyalip
    w2={"scope_breadth":0.10,"payout":0.50,"response_speed":0.10,"competition_low":0.10,"tech_fit":0.20}
    ranked2=sorted(kept,key=lambda p:score(p,w2),reverse=True)
    print("sensitivitas payout-dominan:",[(p["name"],score(p,w2)) for p in ranked2])
    assert ranked2[0]["name"]=="BetaAPI"
    print("OK id50: filter keras mencoret skor tertinggi sekalipun; peringkat sensitif bobot")
