"""Basis pengetahuan (representasi pengetahuan SmartShopper Bot).

  1. Frame             : Profil, Barang, Anggaran (slot dan nilai) -> lihat core/inferensi.py
  2. Jaringan semantik : relasi status -> prioritas -> kebutuhan, kata kunci -> kategori
  3. Aturan produksi   : IF-THEN, dijalankan oleh mesin inferensi (core/inferensi.py)
"""
import re
from core.katalog import DEMO_PRIORITAS

KW_KEBUTUHAN = [
    "makan", "beras", "sembako", "galon", "air minum", "listrik", "token", "air", "kos", "kost", "kontrakan",
    "sewa", "kuota", "pulsa", "internet", "buku", "alat tulis", "print", "fotokopi", "iuran", "spp", "obat",
    "vitamin", "dokter", "periksa", "bensin", "ongkos", "transport", "angkutan", "servis", "perlengkapan kerja",
    "bahan baku", "popok", "susu", "dapur", "laundry", "rusak", "ganti",
    "wifi", "gas", "parkir", "sabun", "sampo", "odol", "mandi", "telur", "minyak", "bpjs", "cicilan", "tagihan",
    "tiket", "kereta", "bus", "potong rambut",
]
KW_KEINGINAN = [
    "tren", "hype", "lucu", "estetik", "aksesori", "aksesoris", "case", "konser", "nonton", "bioskop", "streaming",
    "game", "skin", "jajan", "kopi kekinian", "boba", "baju baru", "sepatu baru", "tas baru", "gadget",
    "self-reward", "healing", "liburan", "nongkrong", "top up", "kado", "traktir",
]
PRIORITAS_KW = {
    "Akademik & sekolah": ["kuliah", "sekolah", "buku", "print", "fotokopi", "alat tulis", "tugas", "kuota", "spp"],
    "Pekerjaan": ["kerja", "kantor", "transport", "ongkos", "kuota"],
    "Usaha": ["bahan baku", "usaha"],
    "Makan & tempat tinggal": ["makan", "beras", "galon", "listrik", "token", "air", "kos", "kost", "kontrakan", "sewa", "laundry"],
    "Kesehatan": ["vitamin", "obat", "dokter", "periksa", "kesehatan"],
    "Transportasi": ["bensin", "ongkos", "angkutan", "servis", "transport"],
    "Keluarga": ["keluarga", "anak", "popok", "susu", "dapur"],
    "Organisasi & kegiatan": ["iuran", "kegiatan"],
}


def cocok_kata(teks, kata):
    """Kata kunci yang cocok; diabaikan bila didahului negasi (tidak/bukan/belum)."""
    t = teks.lower()
    return [w for w in kata if re.search(r"(?<!tidak )(?<!bukan )(?<!belum )\b" + re.escape(w), t)]


def jaringan_semantik_dot(status, prioritas):
    baris = ['digraph G { rankdir=LR; node [shape=box, style=rounded, fontsize=11];']
    baris.append(f'"{status}" -> "Prioritas" [label="punya"];')
    for p in prioritas:
        baris.append(f'"Prioritas" -> "{p}" [label="memilih"];')
        for k in DEMO_PRIORITAS.get(p, [])[:3]:
            baris.append(f'"{p}" -> "{k}" [label="mencakup"];')
            baris.append(f'"{k}" -> "Kebutuhan" [label="is-a"];')
    baris.append('"Tren / self-reward / healing" -> "Keinginan" [label="indicates"];')
    baris.append("}")
    return "\n".join(baris)
