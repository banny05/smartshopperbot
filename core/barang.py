"""Membaca baris kebutuhan, menggabungkan harga AI dan katalog, menghitung biaya per periode."""
import re
from core import ai
from urllib.parse import quote_plus

from core.katalog import KATALOG, HARGA_UMUM
from core.struktur_data import TabelHash, jarak_edit
from core.util import biaya_periode  # noqa: F401  (diekspor untuk app.py)

# Tabel hash katalog: nama dan semua sinonim -> nama baku
_TABEL = TabelHash()
for _nama, (_h, _per, _jml, _sin, _hs) in KATALOG.items():
    _TABEL.taruh(_nama, _nama)
    for _s in _sin:
        _TABEL.taruh(_s, _nama)

_SATUAN = r"(kg|liter|l|buah|pcs|porsi|x)"


def pisah_baris(baris):
    """'beras 5 kg' -> ('beras', 5). Tanpa angka -> (baris, None)."""
    b = baris.strip()
    m = re.search(r"\s+(\d+)\s*" + _SATUAN + r"?$", b.lower())
    if m:
        return b[:m.start()].strip(), int(m.group(1))
    return b, None


def cocokkan_katalog(nama):
    """Urutan: (1) tabel hash persis, (2) kata kunci terpanjang yang ada di dalam nama, (3) Levenshtein <= 2."""
    n = nama.lower().strip()
    hit = _TABEL.ambil(n)
    if hit:
        return hit
    kunci = sorted(_TABEL.semua_kunci(), key=len, reverse=True)
    for k in kunci:
        if len(k) >= 4 and k in n:
            return _TABEL.ambil(k)
    terbaik, jarak = None, 3
    for k in kunci:
        if len(k) >= 4:
            d = jarak_edit(n, k)
            if d < jarak and d <= max(1, len(k) // 4 + 1):
                terbaik, jarak = k, d
    return _TABEL.ambil(terbaik) if terbaik else None


def siapkan_tabel(baris_list, status, kota, pakai_ai=True):
    """Hasil: list dict siap jadi tabel (Barang, Harga satuan, Jumlah, Per, Kategori, Sumber)."""
    entri = []
    for baris in baris_list:
        nama, qty = pisah_baris(baris)
        if nama:
            entri.append((nama, qty, cocokkan_katalog(nama)))
    harga_ai = ai.cari_harga([n for n, _, _ in entri], status, kota) if (pakai_ai and entri and ai.tersedia()) else None
    harga_ai = {k.lower(): v for k, v in (harga_ai or {}).items()}
    hasil = []
    for nama, qty, kat in entri:
        # Setiap barang SELALU mendapat perkiraan harga: AI -> katalog -> perkiraan umum (diberi label cek ulang)
        harga, sumber, per, jml = HARGA_UMUM, "Perkiraan umum (cek ulang)", "Sekali", 1
        if kat:
            h, per, jml, _, hs = KATALOG[kat]
            harga, sumber = hs.get(status, h), "Katalog (perkiraan)"
        if nama.lower() in harga_ai:
            harga, sumber = harga_ai[nama.lower()], ai.sumber_harga()
        hasil.append({"Barang": nama, "Harga satuan": int(harga), "Jumlah": qty or jml, "Per": per,
                      "Kategori": "Otomatis", "Sumber": sumber})
    return hasil


def _kosong(v):
    return v is None or (isinstance(v, float) and v != v) or v == "" or v == 0


def lengkapi_harga(df, status, kota, pakai_ai=True):
    """Isi otomatis harga, jumlah, dan satuan untuk baris BARU (nama terisi, harga/sumber kosong).
    Hasil: (DataFrame baru, jumlah baris yang diisi)."""
    df = df.copy()
    terisi = 0
    for i in df.index:
        nama = str(df.at[i, "Barang"] or "").strip()
        if nama.lower() in ("", "none", "nan") or not _kosong(df.at[i, "Harga satuan"]) or not _kosong(df.at[i, "Sumber"]):
            continue
        baris = siapkan_tabel([nama], status, kota, pakai_ai)
        if not baris:
            continue
        r = baris[0]
        df.at[i, "Barang"] = r["Barang"]
        df.at[i, "Harga satuan"] = r["Harga satuan"]
        df.at[i, "Jumlah"] = r["Jumlah"] if _kosong(df.at[i, "Jumlah"]) else df.at[i, "Jumlah"]
        df.at[i, "Per"] = r["Per"] if _kosong(df.at[i, "Per"]) else df.at[i, "Per"]
        df.at[i, "Kategori"] = "Otomatis" if _kosong(df.at[i, "Kategori"]) else df.at[i, "Kategori"]
        df.at[i, "Sumber"] = r["Sumber"]
        terisi += 1
    return df, terisi


def tautan_cek(nama):
    """Tautan pencarian untuk memeriksa harga sebenarnya (tidak diambil otomatis)."""
    q = quote_plus(pisah_baris(nama)[0])
    return {"Shopee": f"https://shopee.co.id/search?keyword={q}",
            "Tokopedia": f"https://www.tokopedia.com/search?q={q}",
            "Google": f"https://www.google.com/search?q=harga+{q}"}