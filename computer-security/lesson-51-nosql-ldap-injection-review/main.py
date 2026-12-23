"""Ronde 2+3 id51: NoSQL & LDAP Injection (lab lokal, defensif).
Ronde2: login dict-DB rentan operator ($ne) vs aman (paksa string).
Ronde3: escaping filter LDAP RFC 4515 + validasi allowlist username."""
import re

USERS=[{"user":"admin","pass":"s3cret-lab"},{"user":"brio","pass":"hunter2-lab"}]

def login_vuln(user,pw):
    # meniru query Mongo: {"user":user,"pass":pw} -- dict operator lolos
    def match(cond,val):
        if isinstance(cond,dict):
            return all(match_op(op,arg,val) for op,arg in cond.items())
        return cond==val
    def match_op(op,arg,val):
        return {"$ne":val!=arg,"$gt":val>arg,"$regex":bool(re.search(arg,val))}[op]
    return any(match(user,u["user"]) and match(pw,u["pass"]) for u in USERS)

def login_safe(user,pw):
    if not isinstance(user,str) or not isinstance(pw,str):
        return False  # tolak operator object di batas input
    if not re.fullmatch(r"[a-z0-9_.-]{1,64}",user):
        return False
    return any(u["user"]==user and u["pass"]==pw for u in USERS)

def ldap_escape(s):
    # RFC 4515: * ( ) \ NUL harus di-escape sebagai \xx
    return "".join({"*":r"\2a","(":r"\28",")":r"\29","\\":r"\5c","\x00":r"\00"}.get(c,c) for c in s)
def ldap_filter(user): return f"(&(objectClass=person)(uid={ldap_escape(user)}))"

if __name__=="__main__":
    # serangan lab: password {"$ne": ""} membypass login rentan
    assert login_vuln("admin",{"$ne":""}) is True
    assert login_vuln("admin",{"$regex":"^s3"}) is True
    assert login_vuln("admin","salah") is False
    # versi aman: operator ditolak, login sah tetap jalan
    assert login_safe("admin",{"$ne":""}) is False
    assert login_safe({"$gt":""},"x") is False
    assert login_safe("admin","s3cret-lab") is True
    assert login_safe("admin","salah") is False
    # LDAP: payload wildcard/penutup kurung dinetralkan
    assert ldap_escape("admin)(uid=*")=="admin\\29\\28uid=\\2a"
    f=ldap_filter("*)(|(uid=*")
    assert f=="(&(objectClass=person)(uid=\\2a\\29\\28|\\28uid=\\2a))", f
    print("filter aman:",f)
    print("OK id51: $ne/$regex bypass versi rentan, ditolak versi aman; LDAP escape RFC4515")
