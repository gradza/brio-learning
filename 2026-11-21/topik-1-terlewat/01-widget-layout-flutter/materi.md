# Topik 1 — Widget dan Layout di Flutter

**Jalur:** Mobile · **Tanggal:** Sabtu 2026-11-21 · **Status:** Topik 1 yang terlewat dari set hari ini (tidak ada pelajarannya di Space — dipelajari sebagai latihan file nyata)

## 1. Di Flutter, semuanya adalah widget
UI dibangun dari widget yang tersusun seperti pohon (widget tree). `MaterialApp` → `Scaffold` → `Column` → `Text`/`ElevatedButton`. Setiap widget adalah objek Dart yang immutable; yang berubah adalah *state*, bukan widget itu sendiri. Contoh: `Text('Halo')` adalah widget; `Container(color: Colors.blue, child: Text('Halo'))` adalah widget yang membungkus widget lain.

## 2. StatelessWidget vs StatefulWidget
- **StatelessWidget**: tampilannya tidak pernah berubah setelah dibuat. Cocok untuk teks statis, ikon, kartu info. Hanya punya `build()`.
- **StatefulWidget**: punya objek `State` terpisah yang bisa berubah; panggil `setState(() { ... })` untuk memberi tahu Flutter agar me-render ulang. Cocok untuk counter, form, daftar yang bertambah.
- Aturan praktis: mulai dari Stateless; naik ke Stateful hanya saat ada data yang berubah karena interaksi pengguna.

```dart
class CounterPage extends StatefulWidget {
  const CounterPage({super.key});
  @override
  State<CounterPage> createState() => _CounterPageState();
}
class _CounterPageState extends State<CounterPage> {
  int _count = 0;
  @override
  Widget build(BuildContext context) {
    return Column(children: [
      Text('Hitungan: $_count'),
      ElevatedButton(
        onPressed: () => setState(() => _count++),
        child: const Text('Tambah'),
      ),
    ]);
  }
}
```

## 3. Widget tree dan `build()`
`build(BuildContext context)` dipanggil Flutter setiap kali widget perlu digambar (pertama kali, atau setelah `setState`). Jangan taruh efek samping (panggilan jaringan, ubah state) di dalam `build()` — ia harus murni: terima state, kembalikan widget. `BuildContext` adalah pegangan ke posisi widget di tree, dipakai mis. untuk `Theme.of(context)` atau `Navigator.push(context, ...)`.

## 4. Layout dasar: Column, Row, Container
- **Column**: susun anak secara vertikal. `mainAxisAlignment` mengatur sumbu utama (vertikal), `crossAxisAlignment` sumbu silang (horizontal).
- **Row**: sama, tapi horizontal.
- **Container**: kotak serbaguna — `padding`, `margin`, `color`/`decoration`, `width`/`height`, `alignment`, dan satu `child`.

```dart
Column(
  mainAxisAlignment: MainAxisAlignment.center,
  crossAxisAlignment: CrossAxisAlignment.start,
  children: const [
    Text('Nama: Brio'),
    SizedBox(height: 8), // spasi vertikal
    Text('Jalur: Mobile'),
  ],
)
```

## 5. Layout constraints: widget menyesuaikan ruang dari parent
Flutter memakai model *constraints go down, sizes go up*: parent memberi batas (min/max lebar-tinggi), child memilih ukurannya, lalu parent menempatkannya. Karena itu `Column` di dalam `Column` tanpa batas tinggi bisa error *unbounded height* — solusinya bungkus dengan `Expanded`, `Flexible`, atau beri tinggi tetap (`SizedBox`, `Container(height: ...)`). `Expanded` membuat anak mengisi sisa ruang; `Flexible` serupa tapi boleh lebih kecil.

## 6. Daftar: ListView dan ListTile
Untuk daftar yang panjang/scroll, jangan pakai `Column` berisi ratusan anak — pakai `ListView.builder` yang hanya membangun item yang terlihat (lazy). `ListTile` memberi baris standar: `leading` (ikon), `title`, `subtitle`, `trailing`.

```dart
ListView.builder(
  itemCount: tugas.length,
  itemBuilder: (context, i) => ListTile(
    leading: const Icon(Icons.check_box_outline_blank),
    title: Text(tugas[i]),
  ),
)
```

## 7. Hot reload vs hot restart
- **Hot reload** (tombol ⚡ / `r`): menyuntikkan perubahan kode ke Dart VM yang sedang jalan dan me-render ulang, *state tetap terjaga* (counter tidak reset). Untuk perubahan UI/logika `build()`.
- **Hot restart** (`R`): menjalankan ulang aplikasi dari awal, state hilang. Untuk perubahan `main()`, inisialisasi, atau saat hot reload gagal.
- Keduanya jauh lebih cepat daripada rebuild penuh — inilah alasan pengembangan UI Flutter terasa interaktif.

## 8. Pola aplikasi kecil yang benar
`main()` → `runApp(MaterialApp(...))` → `Scaffold(appBar: ..., body: ...)` → widget layout. Pisahkan widget besar menjadi widget kecil yang bisa dipakai ulang, beri `const` pada widget yang tidak berubah (hemat rebuild), dan beri `key` saat daftar item bisa berubah urutan agar Flutter tidak salah memasangkan state dengan item.

```dart
void main() => runApp(const MaterialApp(home: LatihanLayoutPage()));
```
