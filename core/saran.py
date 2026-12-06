"""Analisis dan saran cadangan (tanpa AI). Nada: hangat, tidak menghakimi, konkret dan mudah dijalankan."""
from core.katalog import TIPS
from core.util import rp


def _daftar(xs):
    return ", ".join(x["nama"] for x in xs)


def saran_cadangan(nama, hasil, pot, sisa, sisa_total, total, hari):
    """Kembalikan teks Markdown. Uang tidak dipindah otomatis; semua pemindahan hanya berupa pilihan."""
    n = nama or "kamu"
    kebutuhan = [x for x in hasil if x["kategori"] == "kebutuhan"]
    penuh_k = [x for x in kebutuhan if x["status"] == "Penuh"]
    kurang_k = [x for x in kebutuhan if x["status"] in ("Sebagian", "Belum")]
    tunda_w = [x for x in hasil if x["kategori"] == "keinginan" and x["status"] in ("Ditahan", "Belum", "Sebagian")]
    jalan_w = [x for x in hasil if x["kategori"] == "keinginan" and x["status"] == "Penuh"]
    batas = (pot["kebutuhan"] + pot["keinginan"]) / hari

    o = ["### Ringkasan",
         f"{n}, dari {rp(total)} kamu membagi: kebutuhan {rp(pot['kebutuhan'])}, tabungan {rp(pot['tabungan'])}, "
         f"keinginan {rp(pot['keinginan'])}. {len(penuh_k)} dari {len(kebutuhan)} kebutuhan sudah tertutup penuh. "
         f"Batas belanja harianmu (kebutuhan + keinginan) sekitar {rp(batas)}."]

    o += ["", "### Langkah sekarang"]
    if penuh_k:
        o.append(f"- Bayar dulu kebutuhan yang sudah aman, mulai dari yang paling mendesak: {_daftar(penuh_k[:3])}.")
    if jalan_w:
        o.append(f"- Keinginan yang masih muat di dana keinginan: {_daftar(jalan_w)}. Nikmati tanpa rasa bersalah.")
    o.append(f"- Tabunganmu {rp(pot['tabungan'])} tetap di pos tabungan; sisihkan di awal periode supaya tidak terpakai.")

    if kurang_k:
        kurang = sum(x["biaya"] - x["dana"] for x in kurang_k)
        o += ["", "### Menyiasati kekurangan",
              f"Kebutuhan yang belum tertutup penuh: {_daftar(kurang_k)} (kurang {rp(kurang)}). Beberapa jalan keluar, pilih yang paling nyaman:"]
        for x in kurang_k:
            if TIPS.get(x["baku"]):
                o.append(f"- {x['nama']}: {TIPS[x['baku']]}")
        o.append(f"- Geser dana keinginan ({rp(sisa['keinginan'])}) untuk menutup kekurangan; keinginan ditunda dulu.")
        o.append(f"- Kalau masih kurang dan benar-benar mendesak, ambil sebagian tabungan (maksimal {rp(pot['tabungan'])}). Ini opsi, bukan keharusan.")
        o.append("- Atau pilih pembagian **Hemat** supaya porsi kebutuhan lebih besar.")
    elif sisa_total > 0:
        o += ["", "### Soal sisa dana",
              f"Ada sisa dana {rp(sisa_total)} yang belum terpakai (kebutuhan {rp(sisa['kebutuhan'])}, keinginan {rp(sisa['keinginan'])}). "
              "Uangmu tidak dipindahkan otomatis. Kamu bisa memilih:",
              f"1. **Masukkan ke tabungan**: tabunganmu jadi {rp(pot['tabungan'] + sisa_total)}."]
        if tunda_w:
            muat = [x for x in tunda_w if x["biaya"] - x["dana"] <= sisa_total]
            if muat:
                o.append(f"2. **Beli keinginan yang masih tertunda** karena sisa masih cukup: {_daftar(muat)}.")
            else:
                o.append(f"2. **Beli keinginan yang tertunda** ({_daftar(tunda_w)}): sisa saat ini belum cukup, jadi tunggu periode berikutnya.")
        else:
            o.append("2. **Beli keinginan lain** kalau ada yang kamu butuhkan, selama sisa masih cukup.")
        o.append(f"3. **Simpan sebagai dana darurat** ({rp(sisa_total)}) untuk kebutuhan mendadak.")

    if tunda_w and not kurang_k and sisa_total <= 0:
        o += ["", f"Keinginan yang belum muat ({_daftar(tunda_w)}): coba aturan tunggu 7 hari, kalau masih ingin, beli di periode berikutnya."]

    sudah = {x["nama"] for x in kurang_k}          # jangan ulangi tips yang sudah tampil di bagian kekurangan
    tips = [f"- {x['nama']}: {TIPS[x['baku']]}" for x in sorted(hasil, key=lambda y: -y["biaya"])
            if TIPS.get(x["baku"]) and x["nama"] not in sudah][:2]
    o += ["", "### Tips hemat dan ramah lingkungan"] + tips
    o.append("- Sebelum membeli barang baru, cek dulu apakah bisa diperbaiki, dipinjam, atau dibeli bekas. Lebih hemat dan mengurangi sampah.")
    return "\n".join(o)


def ringkasan_untuk_ai(profil, periode, total, hasil, pot, sisa, sisa_total, k, t, w):
    """Ringkasan angka untuk AI. Tidak memuat nama pengguna maupun kota."""
    baris = [f"Status: {profil.status}; prioritas (berurutan): {', '.join(profil.prioritas)}; periode: {periode}.",
             f"Budget: {rp(total)}. Pembagian {k}/{t}/{w}: kebutuhan {rp(pot['kebutuhan'])}, tabungan {rp(pot['tabungan'])}, keinginan {rp(pot['keinginan'])}.",
             f"Sisa belum terpakai: kebutuhan {rp(sisa['kebutuhan'])}, keinginan {rp(sisa['keinginan'])} (total {rp(sisa_total)}).",
             "Rincian barang (kategori, biaya, dana terpenuhi, status):"]
    for x in hasil:
        baris.append(f"- {x['nama']} ({x['kategori']}): biaya {rp(x['biaya'])}, dana {rp(x['dana'])}, {x['status']}")
    return "\n".join(baris)
