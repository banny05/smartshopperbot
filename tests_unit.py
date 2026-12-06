"""Uji logika inti (jalankan: python tests_unit.py). Uji tampilan dilakukan manual/di browser."""
import random
import pandas as pd
from core import alokasi, barang, inferensi, util
from core.inferensi import Barang, Profil
from core.struktur_data import AntrianPrioritas, jarak_edit, urut_gabung

assert [util.parse_nominal(x) for x in ["1.800.000", "1800000", "1,8jt", "800rb", "1,5", "abc"]] == [1800000, 1800000, 1800000, 800000, None, None]
assert jarak_edit("laundri", "laundry") == 1 and urut_gabung([3, 1, 2]) == [1, 2, 3]
pq = AntrianPrioritas(); [pq.dorong(x, x) for x in (5, 1, 3)]; assert [pq.ambil() for _ in range(3)] == [1, 3, 5]

df = pd.DataFrame([{"Barang": "sabun", "Harga satuan": None, "Jumlah": None, "Per": None, "Kategori": None, "Sumber": None},
                   {"Barang": "alat pancing unik", "Harga satuan": None, "Jumlah": None, "Per": None, "Kategori": None, "Sumber": None}])
d, n = barang.lengkapi_harga(df, "Pelajar / Mahasiswa", "", False)
assert n == 2 and (d["Harga satuan"] > 0).all()         # setiap barang baru selalu mendapat perkiraan harga

random.seed(1)
P = Profil("x", "Pelajar / Mahasiswa", "", ["Akademik & sekolah", "Kesehatan"])
nama = ["buku kuliah", "kopi", "laundri", "sewa kos", "boba", "vitamin", "tidak rusak, cuma lucu", "konser", "xyzzy", "kuota"]
for _ in range(500):
    its = [Barang(random.choice(nama), random.randint(5000, 900000)) for _ in range(random.randint(1, 8))]
    for b in its: b.keterangan = barang.cocokkan_katalog(b.nama) or ""
    total = random.randint(100000, 3000000)
    k, t, w = random.choice([(70, 20, 10), (60, 25, 15), (50, 30, 20)])
    inferensi.klasifikasi(its, P)
    h, pot, sisa, sisa_total = alokasi.bagi_dana(its, total, k, t, w)
    dk = sum(x["dana"] for x in h if x["kategori"] == "kebutuhan"); dw = sum(x["dana"] for x in h if x["kategori"] == "keinginan")
    assert dk <= pot["kebutuhan"] and dw <= pot["keinginan"]
    assert dk + dw + sisa_total == pot["kebutuhan"] + pot["keinginan"]        # uang di pos tidak hilang/pindah
    assert pot["tabungan"] == total * t // 100                               # tabungan tetap = porsi tabungan
    if any(x["kategori"] == "kebutuhan" and x["status"] in ("Sebagian", "Belum") for x in h):
        assert all(x["dana"] == 0 for x in h if x["kategori"] == "keinginan")
print("semua uji logika lolos")
