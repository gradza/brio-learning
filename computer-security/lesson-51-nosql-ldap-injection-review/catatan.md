# id51 NoSQL & LDAP Injection — ronde 2+3
- Akar: input user jadi operator query ({"$ne":""}) bukan nilai.
- Fix: paksa tipe string + allowlist format di batas input; LDAP escape RFC 4515 (* ( ) \ NUL).
- Kuis inti: sanitasi blacklist kata kunci kalah dari penolakan tipe/operator.
