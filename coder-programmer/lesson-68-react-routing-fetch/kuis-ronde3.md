# L68 Kuis Ronde 3 (baru)
Q1: Bagaimana membuat nested route /pengguna/:id/posts?
A1: <Route path="/pengguna/:id/posts" element={<PostsPengguna/>} /> dan baca id via useParams.
Q2: Berapa posts pengguna id=1 di jsonplaceholder?
A2: 10 posts. Terverifikasi ronde3-test.js.
Q3: Apa itu data fetching di useEffect dan risikonya?
A3: Fetch saat komponen mount; risiko: race condition bila id berubah cepat — atasi dengan AbortController/cleanup.
