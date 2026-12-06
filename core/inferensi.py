"""Mesin inferensi: forward chaining di atas aturan produksi IF-THEN.

Working memory = fakta pada frame Barang (kategori, urgensi, skor). Siklus match-fire diulang
sampai tidak ada aturan baru yang terpicu. Hasilnya (kategori dan skor) dipakai core/alokasi.py.
"""
from dataclasses import dataclass, field
from core import pengetahuan as kb


@dataclass
class Profil:                     # Frame Profil
    nama: str
    status: str
    kota: str
    prioritas: list               # urutan = urutan prioritas


@dataclass
class Barang:                     # Frame Barang
    nama: str
    biaya: int
    kategori_manual: str = ""
    keterangan: str = ""         # nama baku katalog, membantu klasifikasi saat nama salah ketik
    kategori: str = ""
    urgensi: str = ""
    skor: int = 0
    dikenali: bool = True
    jejak: list = field(default_factory=list)


def _t(b): return f"{b.nama} {b.keterangan}"


def _u1(b, wm): return bool(b.kategori_manual) and not b.kategori
def _u1a(b, wm):
    b.kategori = b.kategori_manual
    b.urgensi = "tinggi" if b.kategori == "kebutuhan" else "rendah"

def _k1(b, wm): return not b.kategori and kb.cocok_kata(_t(b), kb.KW_KEBUTUHAN) and not kb.cocok_kata(_t(b), kb.KW_KEINGINAN)
def _k1a(b, wm): b.kategori, b.urgensi = "kebutuhan", "tinggi"

def _k2(b, wm): return not b.kategori and kb.cocok_kata(_t(b), kb.KW_KEINGINAN)
def _k2a(b, wm): b.kategori, b.urgensi = "keinginan", "rendah"

def _k3(b, wm): return not b.kategori
def _k3a(b, wm): b.kategori, b.urgensi, b.dikenali = "kebutuhan", "sedang", False

def _s1(b, wm): return bool(b.kategori) and bool(b.urgensi) and b.skor == 0
def _s1a(b, wm):
    b.skor = {("kebutuhan", "tinggi"): 8, ("kebutuhan", "sedang"): 6,
              ("keinginan", "rendah"): 2, ("keinginan", "sedang"): 3}[(b.kategori, b.urgensi)]

def _bonus(b, wm):
    """Prioritas pertama +3, kedua +2, ketiga dan seterusnya +1."""
    best = 0
    for i, p in enumerate(wm["prioritas"]):
        if kb.cocok_kata(_t(b), kb.PRIORITAS_KW.get(p, [])):
            best = max(best, max(1, 3 - i))
    return best
def _s2(b, wm): return b.kategori == "kebutuhan" and b.skor > 0 and _bonus(b, wm) > 0 and "S2" not in [r for r, _ in b.jejak]
def _s2a(b, wm): b.skor += _bonus(b, wm)

ATURAN = [
    ("U1", "Jika pengguna mengoreksi kategori, ikuti pilihan pengguna", _u1, _u1a),
    ("K1", "Jika nama mengandung kata kebutuhan, kategori = kebutuhan, urgensi tinggi", _k1, _k1a),
    ("K2", "Jika mengandung kata tren/self-reward/healing, kategori = keinginan, urgensi rendah", _k2, _k2a),
    ("K3", "Jika tidak dikenali, anggap kebutuhan (urgensi sedang) dan minta pengguna memeriksa", _k3, _k3a),
    ("S1", "Skor dasar dari kategori dan urgensi (kebutuhan 8/6, keinginan 2/3)", _s1, _s1a),
    ("S2", "Jika kebutuhan sesuai prioritas pengguna, skor ditambah (+3/+2/+1 sesuai urutan prioritas)", _s2, _s2a),
]


def forward_chain(barang, wm):
    sudah, berubah = set(), True
    while berubah:
        berubah = False
        for kode, ket, cond, aksi in ATURAN:
            if kode not in sudah and cond(barang, wm):
                aksi(barang, wm)
                sudah.add(kode)
                barang.jejak.append((kode, ket))
                berubah = True
    return barang


def klasifikasi(daftar, profil):
    wm = {"prioritas": profil.prioritas, "status": profil.status}
    for b in daftar:
        b.kategori = ""; b.urgensi = ""; b.skor = 0; b.jejak = []; b.dikenali = True
        forward_chain(b, wm)
    return daftar
