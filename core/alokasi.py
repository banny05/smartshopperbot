"""Pembuatan 3 opsi pembagian, penilaian opsi terbaik, dan pembagian dana per barang (greedy)."""
from core.struktur_data import AntrianPrioritas, urut_gabung

SPLIT_OPSI = [
    ("hemat", "Hemat", 70, 20, 10, "Cocok kalau kebutuhan banyak atau pemasukan terbatas."),
    ("seimbang", "Seimbang", 60, 25, 15, "Pilihan tengah yang aman untuk kebanyakan orang."),
    ("santai", "Santai", 50, 30, 20, "Cocok kalau kebutuhan pokok sudah ringan dan ingin lebih banyak menabung."),
]


def valid_split(k, t, w):
    """Syarat: kebutuhan >= tabungan >= keinginan, total 100 persen."""
    return min(k, t, w) >= 0 and k >= t >= w and k + t + w == 100


assert all(valid_split(o[2], o[3], o[4]) for o in SPLIT_OPSI)


def skor_opsi(total, butuh_k, butuh_w, k, t, w):
    """Makin tinggi makin baik. Kebutuhan kurang -> pengurangan besar; lalu tabungan; lalu keinginan; dana kebutuhan menganggur dikurangi."""
    pot_k, pot_w = total * k / 100, total * w / 100
    tutup = 1.0 if butuh_k <= 0 else min(1.0, pot_k / butuh_k)
    skor = 100 * tutup - (60 if tutup < 1 else 0)
    skor += 0.5 * t
    skor += 0 if butuh_w <= 0 else 10 * min(1.0, pot_w / butuh_w)
    menganggur = 0 if pot_k <= 0 else max(0.0, pot_k - butuh_k) / pot_k
    return skor - 15 * menganggur


def buat_opsi(total, butuh_k, butuh_w):
    opsi = []
    for kode, nama, k, t, w, ket in SPLIT_OPSI:
        opsi.append({"kode": kode, "nama": nama, "k": k, "t": t, "w": w, "ket": ket,
                     "skor": skor_opsi(total, butuh_k, butuh_w, k, t, w),
                     "cukup": total * k / 100 >= butuh_k})
    urut = urut_gabung(opsi, key=lambda o: -o["skor"])      # merge sort, skor tertinggi dulu
    urut[0]["disarankan"] = True
    for o in urut[1:]:
        o["disarankan"] = False
    return urut


def bagi_dana(daftar, total, k, t, w):
    """daftar: list Barang (inferensi). Greedy memakai min-heap: skor tertinggi dibayar lebih dulu.
    Keinginan ditahan bila masih ada kebutuhan yang belum terpenuhi penuh.
    Hasil: (rincian, pot, sisa per pos, sisa_total yang belum terpakai)."""
    pot = {"kebutuhan": total * k // 100, "tabungan": total * t // 100, "keinginan": total * w // 100}
    sisa = dict(pot)
    pq = AntrianPrioritas()
    for b in daftar:
        pq.dorong((-b.skor, b.biaya), b)
    hasil, kebutuhan_kurang = [], False
    while not pq.kosong():
        b = pq.ambil()
        if b.kategori == "kebutuhan":
            dana = min(b.biaya, sisa["kebutuhan"]); sisa["kebutuhan"] -= dana
            if dana < b.biaya:
                kebutuhan_kurang = True
        elif kebutuhan_kurang:
            dana = 0
        else:
            dana = min(b.biaya, sisa["keinginan"]); sisa["keinginan"] -= dana
        if b.kategori == "keinginan" and kebutuhan_kurang and dana == 0:
            status = "Ditahan"
        else:
            status = "Penuh" if dana >= b.biaya else ("Sebagian" if dana > 0 else "Belum")
        hasil.append({"nama": b.nama, "kategori": b.kategori, "skor": b.skor, "biaya": b.biaya,
                      "dana": dana, "status": status, "jejak": [r for r, _ in b.jejak], "dikenali": b.dikenali,
                      "baku": b.keterangan})
    hasil = urut_gabung(hasil, key=lambda x: (-x["skor"], x["biaya"]))
    # Uang tetap di posnya masing-masing. Sisa pos kebutuhan/keinginan TIDAK dipindah otomatis;
    # pengguna diberi pilihan (tabung, beli keinginan, atau dana darurat) di halaman hasil.
    sisa_total = sisa["kebutuhan"] + sisa["keinginan"]
    return hasil, pot, sisa, sisa_total
