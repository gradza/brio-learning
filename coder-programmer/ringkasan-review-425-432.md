# Review Coder id 425-432 ronde 2+3

- Ronde 2 (review id 209-216) dan ronde 3 (review id 217-224): 16/16 berkas
  latihan nyata di `review-425-r2` s.d. `review-432-r3`, semua lulus uji run
  (Python + Node, assert di tiap berkas), ditandai selesai/Mahir via Space
  `coder-programmer` (completereviewround, quizCorrect=true).
- Topik: 425 API mobile/Flutter, 426 penyimpanan lokal, 427 Docker Compose,
  428 CI/CD GitHub Actions, 429 evaluasi model/overfitting, 430 neural network,
  431 refactoring aman, 432 piramida testing.
- Space sebelum: todayDone 16/16, completedTotal 144, mastered 104,
  reviewsDue 8, XP 21200, streak 3.
- Space sesudah: todayDone 16/16, completedTotal 144, mastered 112,
  reviewsDue 8, XP 22000, streak 3.
- Batch review baru: id 433-440 (greedy, concurrency/threading, Core Web
  Vitals, XSS, microservices, observability, NumPy, pytest).
- Pengganti jujur: Flutter/Dart, Docker, dan sklearn tidak tersedia di VM.
  Logika Flutter disimulasikan state machine Python (+ artefak main.dart);
  compose/workflow divalidasi parser YAML + assert (endpoint web 427 r3
  dijalankan lokal nyata); dataset/logistic regression 429 dibuat manual
  Python murni dengan parameter setara. GitHub Actions/PR nyata tidak dijalankan.
- Angka kunci 429 r3: validasi dummy akurasi 0,932 recall/F1 0; logistik
  balanced terpilih (F1 validasi 0,268), uji sekali F1 0,308 recall 0,889
  vs dummy F1 0. 430 r3 lr 0,5: loss 0,693->0,293, 6/6 benar.
