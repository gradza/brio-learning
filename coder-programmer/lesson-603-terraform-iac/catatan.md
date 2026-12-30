# Catatan 603 — Infrastructure as Code dengan Terraform

`main.tf`: provider AWS, variabel `environment` (dev/staging/prod, ada
validation) + `bucket_prefix`, satu resource `aws_s3_bucket.catatan`,
output `bucket_name`.

Substitusi jujur: `terraform` TIDAK terpasang di VM (`which terraform`
tidak ditemukan, dicek 27 Des 2026), jadi `terraform init/plan` tidak
dijalankan dan tidak ada akun cloud yang disentuh. `main.py` adalah parser
regex sederhana + simulasi plan: state kosong → create bucket (+versioning),
0 destroy; state terisi → plan kosong (idempotent).

Penjelasan rencana perubahan (kata sendiri):
- `+ create aws_s3_bucket.catatan`: bucket baru `brio-belajar-dev-catatan`
  akan dibuat karena deklarasi ada tetapi state belum punya.
- Tidak ada destroy/replace: tidak ada resource di state yang hilang dari
  deklarasi, dan tidak ada atribut pemaksa-ganti yang berubah.
Alur nyata: tulis deklarasi → `plan` (tinjau selisih) → `apply` (eksekusi)
→ state mencatat hasil; plan berikutnya membandingkan deklarasi vs state.

## Kuis
"Perintah terraform plan berfungsi untuk..."
Jawaban: idx1 — "Menampilkan rencana perubahan sebelum benar-benar diterapkan".
Alasan: plan adalah pratinjau selisih deklarasi vs state (create/update/
destroy) tanpa mengubah infrastruktur; yang menerapkan adalah `apply`,
yang menghapus adalah `destroy`.
