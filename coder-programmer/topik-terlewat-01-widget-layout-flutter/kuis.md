# Kuis — Widget dan Layout di Flutter (3 soal)

## Soal 1
Kapan sebaiknya memakai StatefulWidget, bukan StatelessWidget?
- A. Saat widget hanya menampilkan teks statis
- B. Saat tampilan widget harus berubah karena interaksi pengguna (mis. counter bertambah)
- C. Saat widget tidak punya anak sama sekali
- D. Saat aplikasi hanya punya satu layar

**Jawaban: B**
**Alasan:** StatefulWidget punya objek State yang bisa berubah; perubahan dipicu lewat `setState()` lalu Flutter me-render ulang. Teks statis cukup StatelessWidget.

## Soal 2
Apa yang terjadi jika `ListView` diletakkan langsung di dalam `Column` tanpa `Expanded`, `Flexible`, atau tinggi tetap?
- A. ListView otomatis mengisi seluruh layar
- B. Error *unbounded height* karena ListView tidak mendapat batas tinggi dari parent
- C. ListView berubah menjadi Row
- D. Tidak terjadi apa-apa, tampil normal

**Jawaban: B**
**Alasan:** Model constraints Flutter: parent memberi batas, child memilih ukuran. Column memberi tinggi tak terbatas ke anaknya, sedangkan ListView butuh batas tinggi yang pasti — solusinya bungkus dengan `Expanded`.

## Soal 3
Apa perbedaan hot reload dan hot restart?
- A. Sama saja, hanya nama berbeda
- B. Hot reload menjaga state tetap ada, hot restart menjalankan ulang aplikasi dari awal dan state hilang
- C. Hot reload lebih lambat daripada hot restart
- D. Hot restart hanya bisa dipakai untuk perubahan warna

**Jawaban: B**
**Alasan:** Hot reload menyuntikkan perubahan kode ke Dart VM yang sedang jalan dan state terjaga; hot restart menjalankan ulang aplikasi dari `main()`, sehingga counter dll. kembali ke nilai awal.
