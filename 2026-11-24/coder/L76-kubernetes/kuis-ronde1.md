# L76 Kuis Ronde 1 (Space)
Q: Pod itu apa?
A: Satu atau beberapa container yang berjalan bersama sebagai unit terkecil.
Verifikasi: deployment.yaml — template Pod berisi 1 container nginx; simulasi ronde1.py
menunjukkan controller mengelola Pod sebagai unit (hapus 1 Pod -> 1 Pod baru). BENAR.
SUBSTITUSI: Minikube/kubectl tidak terinstal; YAML tervalidasi parse + controller disimulasikan.
