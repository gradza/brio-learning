"""Parser sederhana + simulasi terraform plan (lesson 603).

Terraform TIDAK terpasang di VM (which terraform -> tidak ditemukan),
jadi ini substitusi jujur: main.py membaca main.tf, memvalidasi resource
dan variabel, lalu mensimulasikan plan terhadap state kosong.
"""
import re
import shutil
from pathlib import Path

TF = Path(__file__).with_name("main.tf")


def parse(teks: str) -> dict:
    resources = re.findall(r'resource\s+"([^"]+)"\s+"([^"]+)"', teks)
    variables = re.findall(r'variable\s+"([^"]+)"', teks)
    outputs = re.findall(r'output\s+"([^"]+)"', teks)
    defaults = dict(re.findall(r'variable\s+"([^"]+)"\s*\{[^}]*?default\s*=\s*"([^"]*)"',
                               teks, flags=re.S))
    return {"resources": resources, "variables": variables,
            "outputs": outputs, "defaults": defaults}


def simulasi_plan(parsed: dict, state: dict) -> list[str]:
    """Plan = selisih deklarasi vs state. State kosong -> semua create."""
    aksi = []
    for tipe, nama in parsed["resources"]:
        alamat = f"{tipe}.{nama}"
        if alamat not in state:
            aksi.append(f"+ create {alamat}")
    for alamat in state:
        if alamat not in {f"{t}.{n}" for t, n in parsed["resources"]}:
            aksi.append(f"- destroy {alamat}")
    return aksi


def main() -> None:
    ada_terraform = shutil.which("terraform") is not None
    print(f"terraform terpasang di VM: {ada_terraform} "
          f"({'plan sungguhan bisa jalan' if ada_terraform else 'SIMULASI saja'})")

    parsed = parse(TF.read_text(encoding="utf-8"))
    assert ("aws_s3_bucket", "catatan") in parsed["resources"], "bucket hilang"
    assert "environment" in parsed["variables"], "variabel environment hilang"
    assert parsed["defaults"].get("environment") == "dev"
    assert "bucket_name" in parsed["outputs"]

    # Nama bucket hasil interpolasi variabel default.
    nama_bucket = (f"{parsed['defaults']['bucket_prefix']}-"
                   f"{parsed['defaults']['environment']}-catatan")
    assert nama_bucket == "brio-belajar-dev-catatan", nama_bucket

    plan = simulasi_plan(parsed, state={})
    creates = [a for a in plan if a.startswith("+ create")]
    destroys = [a for a in plan if a.startswith("- destroy")]
    assert len(creates) == 1 and "aws_s3_bucket.catatan" in creates[0], plan
    assert len(destroys) == 0, plan

    # Plan kedua setelah apply (state terisi) harus kosong: idempotent.
    state = {f"{t}.{n}": {} for t, n in parsed["resources"]}
    assert simulasi_plan(parsed, state) == []

    for baris in plan:
        print(" ", baris)
    print(f"PASS lesson-603: {len(creates)} create, {len(destroys)} destroy, "
          f"bucket={nama_bucket}, plan ulang kosong (idempotent)")


if __name__ == "__main__":
    main()
