"""Status, prioritas per status, katalog harga cadangan, dan tips hemat.

PERHATIAN: harga katalog hanya PERKIRAAN AWAL (dipakai saat AI tidak aktif). Pengguna selalu bisa mengubahnya.
KATALOG: nama -> (harga satuan, per, jumlah bawaan, sinonim, harga khusus per status)
"""
SISWA = "Pelajar / Mahasiswa"
STATUS_LIST = [SISWA, "Pekerja", "Lainnya"]

PRIORITAS = {
    SISWA:      ["Akademik & sekolah", "Makan & tempat tinggal", "Kesehatan", "Transportasi", "Organisasi & kegiatan"],
    "Pekerja":  ["Pekerjaan", "Makan & tempat tinggal", "Kesehatan", "Transportasi", "Keluarga"],
    "Lainnya":  ["Makan & tempat tinggal", "Kesehatan", "Transportasi", "Keluarga", "Usaha"],
}

HARGA_UMUM = 25000      # cadangan terakhir bila barang tidak dikenali dan AI tidak aktif; selalu diberi label "cek ulang"

KATALOG = {
    "makan":             (15000, "Hari", 3, ["makan harian", "makan siang", "makan malam", "konsumsi"], {SISWA: 13000, "Pekerja": 25000}),
    "beras":             (14000, "Bulan", 5, ["sembako"], {}),
    "telur":             (30000, "Bulan", 2, [], {}),
    "minyak goreng":     (20000, "Bulan", 2, ["minyak"], {}),
    "gas elpiji":        (25000, "Bulan", 2, ["gas", "tabung gas"], {}),
    "sewa kos":          (800000, "Bulan", 1, ["kos", "kost", "sewa kamar", "kontrakan"], {}),
    "listrik & air":     (100000, "Bulan", 1, ["listrik", "token listrik", "token", "air pdam"], {}),
    "wifi":              (300000, "Bulan", 1, ["internet rumah", "indihome"], {}),
    "galon air minum":   (20000, "Minggu", 2, ["galon", "air galon", "air minum"], {}),
    "kuota internet":    (60000, "Bulan", 1, ["kuota", "paket data", "data internet", "pulsa"], {}),
    "laundry":           (7000, "Minggu", 3, ["laundri", "londri", "cuci baju"], {}),
    "sabun & perlengkapan mandi": (50000, "Bulan", 1, ["sabun", "sampo", "odol", "perlengkapan mandi"], {}),
    "potong rambut":     (30000, "Bulan", 1, ["cukur rambut", "barbershop"], {}),
    "bensin":            (50000, "Minggu", 1, ["bbm", "pertalite"], {}),
    "ongkos angkutan":   (15000, "Hari", 2, ["angkot", "ojek", "transport", "transportasi", "busway", "transport ke tempat kerja"], {}),
    "parkir":            (3000, "Hari", 1, [], {}),
    "tiket kereta & bus": (100000, "Sekali", 1, ["kereta", "tiket kereta", "bus", "travel", "tiket bus"], {}),
    "servis kendaraan":  (150000, "Sekali", 1, ["servis motor", "servis", "ganti oli"], {}),
    "buku kuliah":       (150000, "Sekali", 1, ["buku", "textbook", "diktat", "buku pelajaran", "buku sekolah"], {}),
    "iuran sekolah":     (150000, "Bulan", 1, ["spp"], {}),
    "print & fotokopi":  (20000, "Bulan", 1, ["print", "fotokopi", "cetak", "print tugas"], {}),
    "alat tulis":        (30000, "Bulan", 1, ["atk", "pulpen", "buku tulis"], {}),
    "vitamin":           (50000, "Bulan", 1, ["suplemen"], {}),
    "obat":              (30000, "Bulan", 1, ["obat rutin", "obat flu"], {}),
    "periksa dokter":    (150000, "Sekali", 1, ["dokter", "cek kesehatan", "periksa ke dokter"], {}),
    "bpjs kesehatan":    (35000, "Bulan", 1, ["bpjs", "asuransi kesehatan"], {}),
    "iuran organisasi":  (50000, "Bulan", 1, ["iuran ukm", "iuran himpunan", "iuran kegiatan", "iuran ekskul", "iuran"], {}),
    "perlengkapan kerja": (150000, "Bulan", 1, ["alat kerja", "seragam kerja"], {}),
    "kebutuhan dapur":   (300000, "Bulan", 1, ["belanja dapur", "bahan masakan"], {}),
    "popok & susu":      (250000, "Bulan", 1, ["popok", "susu anak", "susu bayi"], {}),
    "bahan baku":        (500000, "Bulan", 1, ["bahan usaha", "stok barang"], {}),
    "cicilan":           (500000, "Bulan", 1, ["tagihan cicilan", "kredit"], {}),
    "kopi kekinian":     (25000, "Minggu", 2, ["kopi", "boba", "minuman kekinian"], {}),
    "jajan":             (15000, "Hari", 1, ["camilan", "snack"], {}),
    "nongkrong":         (50000, "Minggu", 1, ["hangout", "makan di luar"], {}),
    "nonton & streaming": (55000, "Bulan", 1, ["streaming", "netflix", "bioskop", "nonton"], {}),
    "game & top up":     (50000, "Bulan", 1, ["game", "top up", "topup"], {}),
    "baju baru":         (150000, "Sekali", 1, ["pakaian baru", "kaos", "baju"], {}),
    "sepatu baru":       (300000, "Sekali", 1, ["sepatu"], {}),
    "tas baru":          (200000, "Sekali", 1, ["tas"], {}),
    "case hp":           (75000, "Sekali", 1, ["casing", "aksesori hp"], {}),
    "konser":            (500000, "Sekali", 1, ["tiket konser", "healing", "liburan"], {}),
}

# Kebutuhan awal per prioritas (mode demo / cadangan saat AI tidak aktif); nama harus ada di KATALOG
DEMO_PRIORITAS = {
    "Akademik & sekolah": ["buku kuliah", "kuota internet", "print & fotokopi", "alat tulis"],
    "Pekerjaan": ["ongkos angkutan", "kuota internet", "perlengkapan kerja"],
    "Usaha": ["bahan baku", "kuota internet"],
    "Makan & tempat tinggal": ["makan", "sewa kos", "listrik & air", "galon air minum", "beras", "laundry"],
    "Kesehatan": ["vitamin", "obat", "periksa dokter"],
    "Transportasi": ["bensin", "ongkos angkutan", "servis kendaraan"],
    "Keluarga": ["kebutuhan dapur", "popok & susu"],
    "Organisasi & kegiatan": ["iuran organisasi"],
}

# Tips hemat umum per barang (saran, bukan klaim angka)
TIPS = {
    "makan": "Masak sendiri atau bawa bekal beberapa hari dalam seminggu biasanya jauh lebih hemat daripada membeli terus.",
    "beras": "Beli kemasan besar atau saat promo biasanya lebih murah per kilo.",
    "sewa kos": "Bandingkan kos lain di sekitar, atau cari teman sekamar supaya biaya dibagi.",
    "listrik & air": "Cabut charger dan matikan perangkat yang tidak dipakai untuk menekan tagihan.",
    "galon air minum": "Isi ulang galon biasanya lebih murah daripada membeli galon baru.",
    "kuota internet": "Bandingkan paket data, dan manfaatkan WiFi kampus atau kantor.",
    "laundry": "Cuci sendiri pakaian ringan dan pakai laundry kiloan untuk sisanya.",
    "bensin": "Gabungkan beberapa keperluan dalam satu perjalanan.",
    "ongkos angkutan": "Cek kartu langganan angkutan umum atau berbagi tumpangan dengan teman.",
    "servis kendaraan": "Servis berkala mencegah kerusakan yang biayanya lebih besar.",
    "buku kuliah": "Cari bekas, pinjam di perpustakaan, atau patungan dengan teman satu kelas.",
    "print & fotokopi": "Print bolak-balik dan gabung beberapa halaman per lembar.",
    "alat tulis": "Habiskan dulu yang masih ada sebelum membeli baru.",
    "vitamin": "Cek dulu apakah asupan makananmu sudah cukup, lalu beli seperlunya.",
    "obat": "Bandingkan harga di beberapa apotek atau manfaatkan fasilitas kesehatan yang kamu punya.",
    "periksa dokter": "Cek dulu fasilitas kesehatan kampus, kantor, atau BPJS.",
    "kopi kekinian": "Seduh sendiri di rumah atau pakai voucher dan promo.",
    "nonton & streaming": "Patungan akun, atau pilih satu layanan saja secara bergantian.",
    "baju baru": "Cari barang bekas berkualitas atau tukar pakaian dengan teman.",
    "sepatu baru": "Perbaiki sepatu lama dulu; kalau membeli, tunggu diskon.",
    "tas baru": "Pakai yang lama selama masih layak.",
    "case hp": "Pakai casing lama selama masih berfungsi.",
    "konser": "Sisihkan sedikit tiap periode khusus untuk ini.",
    "nongkrong": "Pilih tempat dengan harga bersahabat atau bawa minum sendiri.",
    "jajan": "Bawa bekal ringan dari rumah.",
}
