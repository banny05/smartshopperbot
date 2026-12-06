# SmartShopper Bot

Aplikasi web Streamlit untuk mengatur uang sesuai status dan kebutuhan pengguna. Tampilan satu kolom, nyaman di HP, tablet, maupun laptop. Mendukung **SDG 12** (konsumsi dan produksi yang bertanggung jawab).

## Alur aplikasi
1. **Profil**: nama, kota (opsional), status (Pelajar / Mahasiswa, Pekerja, Lainnya), lalu prioritas kebutuhan: cukup ketuk pilihan yang tampil (maksimal 3). Urutan ketukan = urutan prioritas.
2. **Budget**: periode (bulanan, mingguan, harian) dan jumlah uang. Titik pemisah ribuan muncul otomatis saat mengetik (`1.800.000`); singkatan `1,8jt` dan `800rb` juga diterima.
3. **Daftar kebutuhan**: AI membaca kebutuhan sesuai status dan prioritas, mengisi daftar awal. Tekan **Cek harga**; setiap barang selalu mendapat perkiraan harga. Barang baru ditambah lewat kolom **Tambah barang baru** (harga terisi otomatis). Tabel bisa diedit penuh, ada tombol Urungkan, dan tautan cek harga di Shopee/Tokopedia.
4. **Pembagian**: 3 pilihan Kebutuhan/Tabungan/Keinginan (semua memenuhi kebutuhan ≥ tabungan ≥ keinginan), yang terbaik ditandai **Disarankan**. Bisa atur sendiri; pembagian yang melanggar syarat ditolak.
5. **Hasil**: alokasi uang (uang tiap pos tetap di posnya), batas belanja per hari, sisa dana beserta pilihannya (masuk tabungan, beli keinginan yang tertunda, atau dana darurat), saran, rincian dana per barang, proyeksi tabungan dengan rumus yang jelas, unduhan TXT dan CSV.

## Menjalankan
```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```
Isi `GEMINI_API_KEY` di `.env` agar AI aktif. Tanpa kunci, aplikasi berjalan di **mode demo** (katalog dan aturan bawaan).

## Membuka dari HP
- Satu WiFi: `streamlit run app.py --server.address 0.0.0.0`, buka `http://IP-LAPTOP:8501`.
- Dari mana saja: deploy ke Streamlit Community Cloud, isi kunci di **Settings > Secrets** (format: `.streamlit/secrets.toml.example`).

## Struktur folder
```
app.py                 Tampilan dan alur 5 langkah
core/ai.py             Koneksi Gemini: analisis status, pencarian harga (Google Search), saran
core/barang.py         Membaca baris kebutuhan, menggabungkan harga AI dan katalog, biaya per periode
core/katalog.py        Status, prioritas per status, katalog harga cadangan
core/pengetahuan.py    Basis pengetahuan: kata kunci, jaringan semantik
core/inferensi.py      Frame (Profil, Barang) dan mesin inferensi forward chaining
core/alokasi.py        3 opsi pembagian, penilaian opsi terbaik, pembagian dana per barang
core/saran.py          Analisis dan saran cadangan tanpa AI
core/struktur_data.py  Struktur data dan algoritma
tests_unit.py          Uji logika inti
core/util.py           Format rupiah, pembaca nominal, konversi periode
```

## Representasi pengetahuan dan inferensi
- **Representasi**: frame (Profil, Barang), jaringan semantik (status → prioritas → kebutuhan; kata kunci → kategori), aturan produksi IF-THEN.
- **Inferensi**: forward chaining. Aturan K1-K3 (klasifikasi), S1-S2 (skor, bonus sesuai urutan prioritas), U1 (koreksi pengguna) dijalankan berulang di atas working memory sampai tidak ada aturan baru yang terpicu.

## Struktur data dan algoritma
| Struktur/algoritma | Dipakai untuk |
| --- | --- |
| Tabel hash dengan chaining (`TabelHash`) | Mencari harga katalog dari nama dan sinonim |
| Jarak edit Levenshtein (`jarak_edit`) | Mencocokkan nama yang salah ketik (`laundri` → `laundry`) |
| Stack (`Tumpukan`) | Riwayat perubahan tabel untuk tombol Urungkan |
| Priority queue min-heap (`AntrianPrioritas`) | Membagikan dana mulai dari skor tertinggi (greedy) |
| Merge sort (`urut_gabung`) | Mengurutkan opsi berdasarkan skor dan rincian hasil |

## Memilih opsi terbaik
Skor opsi: kebutuhan tertutup penuh (bobot terbesar, pengurangan besar bila kurang), lalu porsi tabungan, lalu keinginan yang terpenuhi, dikurangi dana kebutuhan yang menganggur. Keinginan ditahan bila kebutuhan belum tertutup penuh.

## Soal harga
Aplikasi **tidak** mengambil harga realtime langsung dari Shopee, GoFood, atau GrabFood: setahu kami layanan itu tidak menyediakan API harga terbuka untuk umum, dan mengambil datanya secara otomatis (scraping) melanggar ketentuan layanan serta mudah rusak. Sebagai gantinya, urutan harga: (1) AI + Google Search bila ada kunci, (2) katalog bawaan, (3) perkiraan umum berlabel "cek ulang". Harga selalu bisa diubah, dan tersedia tautan pencarian Shopee/Tokopedia untuk memeriksa harga sebenarnya.

## Pengujian
`python tests_unit.py` menguji logika inti (parser nominal, struktur data, pengisian harga otomatis, dan invarian alokasi pada 500 kasus acak).

## Catatan
- Harga katalog hanya perkiraan awal; pengguna selalu bisa mengubahnya.
- Yang dikirim ke AI: status, kota (untuk harga), prioritas, nama barang, dan angka ringkasan hasil (untuk saran). Nama pengguna tidak dikirim.
- Streamlit versi baru menghapus `components.html`; kode otomatis memakai `st.iframe` bila tersedia.
- Saran bukan nasihat keuangan profesional.
