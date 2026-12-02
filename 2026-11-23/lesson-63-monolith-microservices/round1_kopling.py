# Monolith: semua modul satu proses — 1 deploy, blast radius 100%.
# Microservices: 4 service — deploy independen, blast radius per service.
def blast_radius(modul_gagal, total_modul): return modul_gagal / total_modul
def ketersediaan(avail_service, n): return avail_service ** n  # deret: semua harus hidup
mono = {'deploy_menit': 25, 'modul': 12, 'blast': blast_radius(12, 12)}
micro = {'deploy_menit': 4, 'service': 4, 'blast_per_service': blast_radius(1, 4),
         'avail_seri': ketersediaan(0.99, 4), 'avail_paralel_min1': 1 - (1 - 0.99) ** 4}
assert mono['blast'] == 1.0 and micro['blast_per_service'] == 0.25
print(f"L63R1 monolith: deploy {mono['deploy_menit']} mnt, 1 modul gagal -> blast {mono['blast']*100:.0f}% sistem")
print(f"L63R1 microservices: deploy {micro['deploy_menit']} mnt/service, 1 service gagal -> blast {micro['blast_per_service']*100:.0f}%")
print(f"L63R1 avail 4x99% seri = {micro['avail_seri']:.4f} vs butuh >=1 hidup = {micro['avail_paralel_min1']:.6f}")
print('L63R1 PASS')
