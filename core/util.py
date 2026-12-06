import os, re

PERIODE_HARI = {"Bulan": 30, "Minggu": 7, "Hari": 1}


def rp(n):
    return "Rp" + f"{int(round(n)):,}".replace(",", ".")


def format_titik(n):
    """1800000 -> '1.800.000' (tanpa awalan Rp)."""
    return f"{int(n):,}".replace(",", ".")


def parse_nominal(teks):
    """'1500000', '1.500.000', '1,5jt', '800rb', 'Rp 2 juta' -> int. Gagal -> None."""
    if teks is None:
        return None
    t = str(teks).lower().replace("rp", "").replace(" ", "")
    m = re.fullmatch(r"(\d+(?:[.,]\d+)*)(jt|juta|rb|ribu|k)?", t)
    if not m:
        return None
    angka, suf = m.groups()
    if suf:
        mult = {"jt": 1e6, "juta": 1e6, "rb": 1e3, "ribu": 1e3, "k": 1e3}[suf]
        try:
            return int(round(float(angka.replace(",", ".")) * mult))
        except ValueError:
            return None
    if re.fullmatch(r"\d+[.,]\d{1,2}", angka):      # '1,5' atau '1.5' tanpa jt/rb: ambigu, tolak
        return None
    return int(re.sub(r"[.,]", "", angka))


def faktor_periode(per, periode):
    """Berapa kali sebuah pengeluaran terjadi dalam satu periode budget."""
    hari = PERIODE_HARI[periode]
    return {"Sekali": 1.0, "Hari": hari, "Minggu": hari / 7, "Bulan": hari / 30}[per]


def biaya_periode(harga, jumlah, per, periode):
    return int(round(harga * jumlah * faktor_periode(per, periode)))


def muat_env(path=".env"):
    """Baca file .env sederhana tanpa library tambahan."""
    if os.path.exists(path):
        for baris in open(path, encoding="utf-8"):
            baris = baris.strip()
            if baris and not baris.startswith("#") and "=" in baris:
                k, v = baris.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def ambil_rahasia(nama):
    v = os.environ.get(nama)
    if v:
        return v
    try:
        import streamlit as st
        return st.secrets.get(nama)
    except Exception:
        return None
