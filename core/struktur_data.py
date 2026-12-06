"""Struktur data dan algoritma yang ditulis sendiri (tanpa library) dan dipakai aplikasi."""


class TabelHash:
    """Tabel hash dengan chaining: dipakai untuk mencari harga katalog dari nama/sinonim."""

    def __init__(self, ukuran=64):
        self.ukuran = ukuran
        self.bucket = [[] for _ in range(ukuran)]
        self.jumlah = 0

    def _hash(self, kunci):
        h = 0
        for c in kunci:
            h = (h * 31 + ord(c)) % self.ukuran
        return h

    def taruh(self, kunci, nilai):
        b = self.bucket[self._hash(kunci)]
        for i, (k, _) in enumerate(b):
            if k == kunci:
                b[i] = (kunci, nilai)
                return
        b.append((kunci, nilai))
        self.jumlah += 1

    def ambil(self, kunci, bawaan=None):
        for k, v in self.bucket[self._hash(kunci)]:
            if k == kunci:
                return v
        return bawaan

    def semua_kunci(self):
        for b in self.bucket:
            for k, _ in b:
                yield k


def jarak_edit(a, b):
    """Jarak Levenshtein (pemrograman dinamis): jumlah minimum sisip/hapus/ganti huruf."""
    if len(a) < len(b):
        a, b = b, a
    sebelum = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        baris = [i]
        for j, cb in enumerate(b, 1):
            baris.append(min(sebelum[j] + 1, baris[j - 1] + 1, sebelum[j - 1] + (ca != cb)))
        sebelum = baris
    return sebelum[-1]


class Tumpukan:
    """Stack (LIFO): riwayat perubahan tabel untuk tombol Urungkan."""

    def __init__(self):
        self._isi = []

    def dorong(self, x):
        self._isi.append(x)

    def ambil(self):
        return self._isi.pop() if self._isi else None

    def kosong(self):
        return not self._isi

    def __len__(self):
        return len(self._isi)


class AntrianPrioritas:
    """Priority queue berbasis min-heap: nilai prioritas terkecil keluar lebih dulu."""

    def __init__(self):
        self._h = []
        self._n = 0

    def kosong(self):
        return not self._h

    def dorong(self, prioritas, data):
        self._n += 1
        self._h.append((prioritas, self._n, data))
        i = len(self._h) - 1
        while i > 0:
            p = (i - 1) // 2
            if self._h[i][:2] < self._h[p][:2]:
                self._h[i], self._h[p] = self._h[p], self._h[i]
                i = p
            else:
                break

    def ambil(self):
        if not self._h:
            return None
        atas = self._h[0]
        akhir = self._h.pop()
        if self._h:
            self._h[0] = akhir
            i, n = 0, len(self._h)
            while True:
                kiri, kanan, kecil = 2 * i + 1, 2 * i + 2, i
                if kiri < n and self._h[kiri][:2] < self._h[kecil][:2]:
                    kecil = kiri
                if kanan < n and self._h[kanan][:2] < self._h[kecil][:2]:
                    kecil = kanan
                if kecil == i:
                    break
                self._h[i], self._h[kecil] = self._h[kecil], self._h[i]
                i = kecil
        return atas[2]


def urut_gabung(daftar, key=lambda x: x):
    """Merge sort (stabil), urut menaik berdasarkan key."""
    if len(daftar) <= 1:
        return list(daftar)
    t = len(daftar) // 2
    kiri, kanan = urut_gabung(daftar[:t], key), urut_gabung(daftar[t:], key)
    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        if key(kiri[i]) <= key(kanan[j]):
            hasil.append(kiri[i]); i += 1
        else:
            hasil.append(kanan[j]); j += 1
    return hasil + kiri[i:] + kanan[j:]
