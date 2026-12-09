"""Koneksi ke Gemini (REST). Semua fungsi mengembalikan None bila kunci/jaringan/respons bermasalah,
sehingga aplikasi otomatis memakai katalog dan aturan bawaan (mode demo).

Privasi: yang dikirim hanya status, kota, prioritas, nama barang, dan angka ringkasan hasil. Nama pengguna tidak dikirim.
"""
import json, os, urllib.error, urllib.request
from core.util import ambil_rahasia

def _model():
    """Dibaca saat dipanggil (bukan saat impor), supaya GEMINI_MODEL dari .env ikut terbaca."""
    return os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"


_galat = ""
_akhir = ""


def galat_terakhir():
    """Pesan error panggilan Gemini terakhir (kosong bila berhasil)."""
    return _galat
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def tersedia():
    return bool(ambil_rahasia("GEMINI_API_KEY"))


def _panggil(prompt, cari_web=False, token=900):
    global _galat, _akhir
    kunci = ambil_rahasia("GEMINI_API_KEY")
    if not kunci:
        _galat = "GEMINI_API_KEY tidak terbaca"
        return None
    isi = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"maxOutputTokens": token}}
    if cari_web:
        isi["tools"] = [{"google_search": {}}]          # pencarian harga terbaru
    req = urllib.request.Request(URL.format(model=_model()), data=json.dumps(isi).encode(),
                                 headers={"content-type": "application/json", "x-goog-api-key": kunci})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            data = json.load(r)
        _akhir = data["candidates"][0].get("finishReason", "")
        bagian = data["candidates"][0]["content"]["parts"]
        _galat = ""
        return "".join(p.get("text", "") for p in bagian)
    except urllib.error.HTTPError as e:
        try:
            pesan = json.loads(e.read().decode("utf-8", "replace"))["error"]["message"]
        except Exception:
            pesan = ""
        _galat = f"model {_model()}: HTTP {e.code} {pesan[:150]}".strip()
        return None
    except Exception as e:
        _galat = f"model {_model()}: {type(e).__name__} {str(e)[:150]}"
        return None


def _json(teks):
    if not teks:
        return None
    t = teks.strip().replace("```json", "").replace("```", "").strip()
    awal = min([i for i in (t.find("["), t.find("{")) if i >= 0], default=-1)
    if awal < 0:
        return None
    try:
        return json.loads(t[awal:t.rfind("]" if t[awal] == "[" else "}") + 1])
    except Exception:
        return None


def _json_lapor(teks):
    """Seperti _json, tetapi mencatat alasannya bila balasan tidak bisa dibaca (misalnya terpotong)."""
    global _galat
    d = _json(teks)
    if d is None and not _galat:
        _galat = f"balasan tidak bisa dibaca (finishReason={_akhir or '?'}): {(teks or '')[:120]!r}"
    return d


def analisis_status(status, prioritas, kota):
    """Daftar nama kebutuhan pokok yang relevan, atau None."""
    p = (f"Seorang {status} di {kota or 'Indonesia'} dengan prioritas kebutuhan (berurutan): {', '.join(prioritas)}. "
         "Sebutkan 6 sampai 10 kebutuhan pokok rutin atau penting dalam bahasa Indonesia. "
         "Jawab hanya JSON array berisi string nama barang/jasa singkat, tanpa teks lain.")
    d = _json_lapor(_panggil(p, token=4096))
    return [str(x) for x in d][:10] if isinstance(d, list) else None


_sumber_harga = "AI (Google Search)"


def sumber_harga():
    """Label sumber untuk panggilan cari_harga terakhir (dipakai kolom Sumber di tabel)."""
    return _sumber_harga


def _baca_harga(d, daftar_nama):
    """Ubah balasan Gemini menjadi {nama input: harga}. Dicocokkan menurut urutan bila jumlahnya sama
    (nama dari AI boleh sedikit berbeda), jika tidak dicocokkan menurut nama."""
    if not isinstance(d, list):
        return {}
    per_nama = {}
    for x in d:
        try:
            per_nama[str(x["nama"]).strip().lower()] = int(x["harga"])
        except Exception:
            pass
    hasil = {}
    for i, nama in enumerate(daftar_nama):
        h = None
        if len(d) == len(daftar_nama):
            try:
                h = int(d[i]["harga"])
            except Exception:
                h = None
        if h is None:
            h = per_nama.get(str(nama).strip().lower())
        if h is not None and 0 < h < 1_000_000_000:
            hasil[str(nama)] = h
    return hasil


def cari_harga(daftar_nama, status, kota):
    """Harga satuan (Rp) per nama. Dicoba dengan Google Search dulu; bila gagal (misalnya kuota habis),
    Gemini diminta memperkirakan tanpa Google Search. Hasil: {nama: harga} atau None."""
    global _sumber_harga
    konteks = {"Pelajar / Mahasiswa": "harga kantin sekolah atau sekitar kampus",
               "Pekerja": "harga umum perkotaan"}.get(status, "harga umum")
    format_jawab = ('Jawab hanya JSON array seperti [{"nama": "...", "harga": 15000}] '
                    "sesuai urutan daftar, tanpa teks lain.")
    daftar = json.dumps(daftar_nama, ensure_ascii=False)
    p_web = (f"Cari harga satuan terbaru di {kota or 'Indonesia'} (rupiah) untuk daftar berikut, memakai {konteks} "
             f"untuk seorang {status}: {daftar}. " + format_jawab)
    p_est = (f"Perkirakan harga satuan wajar di {kota or 'Indonesia'} (rupiah) untuk daftar berikut, memakai {konteks} "
             f"untuk seorang {status}: {daftar}. Ini perkiraan, bukan harga pasti. " + format_jawab)
    for pakai_web, prompt, label in ((True, p_web, "AI (Google Search)"), (False, p_est, "AI (perkiraan)")):
        hasil = _baca_harga(_json_lapor(_panggil(prompt, cari_web=pakai_web, token=4096)), daftar_nama)
        if hasil:
            _sumber_harga = label
            return hasil
    return None


def saran(ringkasan):
    """Saran terstruktur, konkret, dan ramah berdasarkan ringkasan angka hasil, atau None."""
    p = ("Kamu pendamping keuangan yang hangat, praktis, dan tidak menghakimi. Pengguna sudah membagi uang ke pos "
         "kebutuhan, tabungan, dan keinginan; uang di pos TIDAK boleh dipindah kecuali pengguna memilihnya sendiri.\n"
         "Tulis saran dalam bahasa Indonesia santai dengan format Markdown dan bagian berikut (maksimal 280 kata):\n"
         "### Ringkasan\n(1-2 kalimat, sebut angka)\n"
         "### Langkah sekarang\n(2-4 poin konkret yang menyebut nama barang dan nominal)\n"
         "### Menyiasati kekurangan\n(hanya jika ada kebutuhan yang belum tertutup: alternatif lebih murah/bekas/bertahap, "
         "dan pilihan menggeser dana keinginan atau tabungan sebagai opsi, bukan keharusan)\n"
         "### Soal sisa dana\n(hanya jika ada sisa: beri 3 pilihan: masukkan ke tabungan, beli keinginan yang masih "
         "tertunda bila cukup, atau simpan sebagai dana darurat; sebut nominalnya)\n"
         "### Tips hemat dan ramah lingkungan\n(1-2 tips spesifik untuk barang di daftar)\n"
         "Jangan mengarang harga baru, jangan menyalahkan pengguna, dan jangan memakai kalimat umum yang tidak terkait datanya.\n\n"
         "DATA:\n" + ringkasan)
    return _panggil(p, token=4096)