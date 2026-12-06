import csv, io
import pandas as pd
import streamlit as st

from core import ai, alokasi, barang, inferensi, pengetahuan, saran as modul_saran
from core.katalog import DEMO_PRIORITAS, PRIORITAS, STATUS_LIST
from core.struktur_data import Tumpukan
from core.util import PERIODE_HARI, biaya_periode, format_titik, muat_env, parse_nominal, rp

muat_env()
st.set_page_config(page_title="SmartShopper Bot", page_icon="🛍️", layout="centered", initial_sidebar_state="collapsed")
st.markdown("""<style>
.block-container{padding-top:1.5rem;padding-bottom:3rem;max-width:720px}
div.stButton>button, div.stDownloadButton>button{width:100%;border-radius:10px;padding:.6rem 1rem}
</style>""", unsafe_allow_html=True)

TOTAL_LANGKAH = 5
KOLOM = ["Barang", "Harga satuan", "Jumlah", "Per", "Kategori", "Sumber"]
S = st.session_state
for k, v in {"langkah": 1, "nama": "", "kota": "", "status": STATUS_LIST[0], "prioritas": [], "periode": "Bulan",
             "budget_nilai": 0, "analisis": None, "teks_daftar": "", "base": None, "cur": None, "ver": 0,
             "riwayat": Tumpukan(), "opsi_pilih": None, "cust": (60, 25, 15), "saran_cache": {}}.items():
    S.setdefault(k, v)


def ke(n): S.langkah = n
def ulang():
    for k in list(S.keys()):
        del S[k]


def budget():
    return S.budget_nilai          # disimpan terpisah: isi widget dibuang Streamlit saat halaman berganti


def rapikan_budget():
    """Setelah Enter/klik di luar: tulis ulang dengan titik pemisah ribuan (cadangan bila JS tidak jalan)."""
    v = parse_nominal(S.budget_input)
    if v:
        S.budget_input = format_titik(v)


def baris_ada(df):
    return df[df["Barang"].astype(str).str.strip().replace({"None": "", "nan": ""}) != ""]


def df_valid(df):
    if df is None:
        return False
    d = baris_ada(df)
    return len(d) > 0 and all((r["Harga satuan"] or 0) > 0 and (r["Jumlah"] or 0) > 0 for _, r in d.iterrows())


def daftar_barang(df):
    out = []
    for _, r in baris_ada(df).iterrows():
        kat = "" if r["Kategori"] in ("Otomatis", None) or r["Kategori"] != r["Kategori"] else str(r["Kategori"]).lower()
        nama = str(r["Barang"]).strip()
        baku = barang.cocokkan_katalog(barang.pisah_baris(nama)[0])
        out.append(inferensi.Barang(nama, biaya_periode(r["Harga satuan"], r["Jumlah"], r["Per"], S.periode), kat,
                                    keterangan=baku or ""))
    return out


st.title("🛍️ SmartShopper Bot")
st.caption("Atur uang sesuai statusmu: kebutuhan dulu, tabungan terjaga, keinginan tetap dapat tempat.")
if not ai.tersedia():
    st.info("Mode demo: analisis, harga, dan saran memakai katalog dan aturan bawaan.", icon="ℹ️")
st.progress(S.langkah / TOTAL_LANGKAH, text=f"Langkah {S.langkah} dari {TOTAL_LANGKAH}")

# ============================================================ 1. Profil
if S.langkah == 1:
    st.subheader("Profil")
    S.nama = st.text_input("Nama panggilan", S.nama)
    S.kota = st.text_input("Kota (opsional, untuk acuan harga)", S.kota, placeholder="Misalnya: Yogyakarta")
    S.status = st.radio("Status", STATUS_LIST, index=STATUS_LIST.index(S.status), horizontal=True)
    opsi = PRIORITAS[S.status]
    st.markdown("**Prioritas kebutuhan** (ketuk untuk memilih, maksimal 3)")
    pilih = st.pills("Prioritas", opsi, selection_mode="multi", key=f"pills_{S.status}", label_visibility="collapsed") or []
    # urutan klik dipertahankan = urutan prioritas
    S.prioritas = [p for p in S.prioritas if p in pilih] + [p for p in pilih if p not in S.prioritas]
    if S.prioritas:
        st.caption("Urutan prioritas: " + " → ".join(f"{i}. {p}" for i, p in enumerate(S.prioritas, 1)))
    if len(S.prioritas) > 3:
        st.warning("Maksimal 3 prioritas. Ketuk salah satu untuk membatalkannya.")
    st.button("Lanjut", type="primary", on_click=ke, args=(2,),
              disabled=not (S.nama.strip() and 1 <= len(S.prioritas) <= 3))

# ============================================================ 2. Budget
elif S.langkah == 2:
    st.subheader("Budget")
    S.periode = st.radio("Periode", list(PERIODE_HARI), index=list(PERIODE_HARI).index(S.periode), horizontal=True,
                         format_func=lambda p: {"Bulan": "Bulanan", "Minggu": "Mingguan", "Hari": "Harian"}[p])
    if "budget_input" not in S:
        S.budget_input = format_titik(S.budget_nilai) if S.budget_nilai else ""
    st.text_input("Jumlah uang (Rp)", key="budget_input", on_change=rapikan_budget,
                  placeholder="Contoh: 1800000, 1,8jt, atau 800rb. Tekan Enter untuk merapikan.")
    b = parse_nominal(S.budget_input)
    S.budget_nilai = b if (b and b > 0) else 0
    if S.budget_input and (b is None or b <= 0):
        st.error("Format belum dikenali. Contoh: 1800000, 1,8jt, atau 800rb.")
    elif b:
        st.success(f"Budget kamu: {rp(b)} per {S.periode.lower()}")
    c1, c2 = st.columns(2)
    c1.button("Kembali", on_click=ke, args=(1,))
    c2.button("Lanjut", type="primary", on_click=ke, args=(3,), disabled=not (b and b > 0))

# ============================================================ 3. Daftar kebutuhan
elif S.langkah == 3:
    st.subheader("Daftar kebutuhan")
    kunci = (S.status, tuple(S.prioritas), S.kota)
    if S.analisis is None or S.analisis[0] != kunci:
        with st.spinner("Membaca kebutuhan sesuai statusmu..."):
            hasil = ai.analisis_status(S.status, S.prioritas, S.kota) if ai.tersedia() else None
            sumber = "AI"
            if not hasil:
                sumber, hasil = "Katalog bawaan", []
                for p in S.prioritas:
                    for n in DEMO_PRIORITAS.get(p, []):
                        if n not in hasil:
                            hasil.append(n)
            S.analisis = (kunci, hasil, sumber)
            S.teks_daftar = "\n".join(hasil)
            S.base = S.cur = None
    st.caption(f"Daftar awal dari: {S.analisis[2]}. Ubah atau tambah baris sesuka hati (satu barang per baris, boleh `beras 5 kg`).")
    S.teks_daftar = st.text_area("Daftar", S.teks_daftar, height=150)
    if st.button("🔍 Cek harga", type="primary"):
        with st.spinner("Mencari harga..."):
            baris = [x for x in S.teks_daftar.splitlines() if x.strip()]
            S.base = pd.DataFrame(barang.siapkan_tabel(baris, S.status, S.kota, ai.tersedia()), columns=KOLOM)
        S.cur = None; S.riwayat = Tumpukan(); S.ver += 1
    if S.base is not None:
        st.markdown("**Periksa dan ubah tabelnya.** Untuk menambah barang, pakai kolom "
                    "**Tambah barang baru** di bawah tabel; harganya terisi otomatis.")
        edit = st.data_editor(
            S.base, key=f"editor_{S.ver}", num_rows="dynamic", hide_index=True,
            column_config={
                "Harga satuan": st.column_config.NumberColumn(min_value=0, step=1000, format="%d"),
                "Jumlah": st.column_config.NumberColumn(min_value=0, step=1),
                "Per": st.column_config.SelectboxColumn(options=["Sekali", "Hari", "Minggu", "Bulan"]),
                "Kategori": st.column_config.SelectboxColumn(options=["Otomatis", "Kebutuhan", "Keinginan"]),
                "Sumber": st.column_config.TextColumn(disabled=True),
            }).reset_index(drop=True)
        # Barang baru yang diketik pengguna: harga langsung diisi otomatis
        lengkap, n_baru = barang.lengkapi_harga(edit, S.status, S.kota, ai.tersedia())
        if n_baru:
            if S.cur is not None:
                S.riwayat.dorong(S.cur)
            S.base = S.cur = lengkap
            S.ver += 1
            st.rerun()
        if S.cur is None:
            S.cur = edit
        elif not edit.equals(S.cur):
            S.riwayat.dorong(S.cur)            # stack: simpan keadaan sebelumnya
            S.cur = edit

        def urungkan():
            prev = S.riwayat.ambil()
            if prev is not None:
                S.base, S.cur = prev, prev
                S.ver += 1
        def tambah():
            nama = (S.get("tambah_nama") or "").strip()
            if nama:
                baru = barang.siapkan_tabel([nama], S.status, S.kota, ai.tersedia())
                if baru:
                    df = pd.concat([baris_ada(S.cur), pd.DataFrame(baru, columns=KOLOM)], ignore_index=True)
                    S.riwayat.dorong(S.cur)
                    S.base = S.cur = df
                    S.ver += 1
            S.tambah_nama = ""

        st.markdown("**Tambah barang baru**")
        ct = st.columns([3, 1])
        ct[0].text_input("Nama barang", key="tambah_nama", label_visibility="collapsed",
                         placeholder="Contoh: sabun, ojek online, nasi goreng")
        ct[1].button("➕ Tambah", on_click=tambah)
        st.caption("Harganya terisi otomatis (AI atau katalog), tinggal kamu cek.")
        st.button(f"↩️ Urungkan ({len(S.riwayat)})", on_click=urungkan, disabled=S.riwayat.kosong())
        sumber_set = sorted(set(str(x) for x in S.cur["Sumber"].dropna() if str(x)))
        st.caption("Sumber harga: " + ", ".join(sumber_set) + ". Semua harga hanya perkiraan; ubah bila di tempatmu berbeda.")
        if ai.tersedia() and not any(s.startswith("AI") for s in sumber_set):
            st.warning("Kunci AI terbaca, tetapi harga dari AI gagal diambil sehingga memakai katalog. "
                       f"Penyebab terakhir: {ai.galat_terakhir() or 'tidak ada panggilan AI yang berhasil'}")
        if not df_valid(S.cur):
            st.warning("Ada baris dengan harga 0 atau jumlah 0. Lengkapi dulu ya.")
        with st.expander("🔎 Cek harga sebenarnya di marketplace"):
            nama_list = [str(x) for x in baris_ada(S.cur)["Barang"]]
            if nama_list:
                pilih_barang = st.selectbox("Barang", nama_list)
                t = barang.tautan_cek(pilih_barang)
                lc = st.columns(3)
                for col, (nm, url) in zip(lc, t.items()):
                    col.link_button(nm, url)
                st.caption("Tautan membuka pencarian di situs tersebut; harganya tidak diambil otomatis.")
    c1, c2 = st.columns(2)
    c1.button("Kembali", on_click=ke, args=(2,))
    c2.button("Lanjut", type="primary", on_click=ke, args=(4,), disabled=not df_valid(S.cur))
    with st.expander("Peta pengetahuan (jaringan semantik)"):
        st.graphviz_chart(pengetahuan.jaringan_semantik_dot(S.status, S.prioritas))

# ============================================================ 4. Pembagian
elif S.langkah == 4:
    st.subheader("Pembagian uang")
    total = budget()
    profil = inferensi.Profil(S.nama, S.status, S.kota, S.prioritas)
    items = inferensi.klasifikasi(daftar_barang(S.cur), profil)
    butuh_k = sum(b.biaya for b in items if b.kategori == "kebutuhan")
    butuh_w = sum(b.biaya for b in items if b.kategori == "keinginan")
    st.write(f"Budget **{rp(total)}** per {S.periode.lower()}. Total kebutuhan di daftarmu **{rp(butuh_k)}**, keinginan **{rp(butuh_w)}**.")
    opsi = alokasi.buat_opsi(total, butuh_k, butuh_w)
    label = {}
    for o in opsi:
        label[o["kode"]] = (f"{o['nama']} ({o['k']}/{o['t']}/{o['w']})" + ("  ⭐ Disarankan" if o["disarankan"] else "") +
                            f"\nKebutuhan {rp(total * o['k'] // 100)} · Tabungan {rp(total * o['t'] // 100)} · Keinginan {rp(total * o['w'] // 100)}")
    label["custom"] = "Atur sendiri"
    kode_list = [o["kode"] for o in opsi] + ["custom"]
    awal = S.opsi_pilih if S.opsi_pilih in kode_list else opsi[0]["kode"]
    S.opsi_pilih = st.radio("Pilih pembagian", kode_list, index=kode_list.index(awal), format_func=lambda k: label[k])
    sah = True
    if S.opsi_pilih == "custom":
        c = st.columns(3)
        k = c[0].number_input("Kebutuhan %", 0, 100, S.cust[0]); t = c[1].number_input("Tabungan %", 0, 100, S.cust[1])
        w = c[2].number_input("Keinginan %", 0, 100, S.cust[2]); S.cust = (k, t, w)
        sah = alokasi.valid_split(k, t, w)
        if not sah:
            st.error("Pembagian ditolak: harus kebutuhan ≥ tabungan ≥ keinginan dan totalnya 100%.")
    else:
        pilih = next(o for o in opsi if o["kode"] == S.opsi_pilih)
        st.caption(pilih["ket"])
        if not pilih["cukup"]:
            st.warning("Dana kebutuhan di pilihan ini belum cukup untuk seluruh daftarmu. Nanti kuberi saran menyiasatinya.")
    c1, c2 = st.columns(2)
    c1.button("Kembali", on_click=ke, args=(3,))
    c2.button("Lihat hasil", type="primary", on_click=ke, args=(5,), disabled=not sah)

# ============================================================ 5. Hasil
else:
    total = budget()
    profil = inferensi.Profil(S.nama, S.status, S.kota, S.prioritas)
    if S.opsi_pilih == "custom":
        k, t, w = S.cust
    else:
        o = next(o for o in alokasi.SPLIT_OPSI if o[0] == S.opsi_pilih); k, t, w = o[2], o[3], o[4]
    assert alokasi.valid_split(k, t, w)
    items = inferensi.klasifikasi(daftar_barang(S.cur), profil)
    hasil, pot, sisa, sisa_total = alokasi.bagi_dana(items, total, k, t, w)
    hari = PERIODE_HARI[S.periode]

    st.subheader(f"Hasil untuk {S.nama} 🌱")
    st.caption(f"Budget {rp(total)} per {S.periode.lower()}, dibagi {k}% kebutuhan / {t}% tabungan / {w}% keinginan. "
               "Uang di tiap pos tetap di posnya.")
    m = st.columns(3)
    m[0].metric("Kebutuhan", rp(pot["kebutuhan"])); m[1].metric("Tabungan", rp(pot["tabungan"])); m[2].metric("Keinginan", rp(pot["keinginan"]))
    st.info(f"Batas belanja per hari (kebutuhan + keinginan): **{rp((pot['kebutuhan'] + pot['keinginan']) / hari)}**")
    if sisa_total > 0:
        st.success(f"Sisa dana belum terpakai: **{rp(sisa_total)}** (kebutuhan {rp(sisa['kebutuhan'])}, keinginan {rp(sisa['keinginan'])}). "
                   "Uangnya tidak dipindahkan otomatis; pilihan untuk sisa ini ada di bagian Saran.")

    st.markdown("#### Saran")
    ringkas_ai = modul_saran.ringkasan_untuk_ai(profil, S.periode, total, hasil, pot, sisa, sisa_total, k, t, w)
    if ai.tersedia():
        if ringkas_ai not in S.saran_cache:                      # panggil AI sekali saja per hasil
            with st.spinner("Menyusun saran..."):
                S.saran_cache[ringkas_ai] = ai.saran(ringkas_ai)
        teks = S.saran_cache[ringkas_ai]
    else:
        teks = None
    st.markdown(teks or modul_saran.saran_cadangan(S.nama, hasil, pot, sisa, sisa_total, total, hari))

    st.markdown("#### Rincian dana per barang")
    ikon = {"Penuh": "✅ Penuh", "Sebagian": "🟡 Sebagian", "Belum": "⏳ Belum", "Ditahan": "⏸️ Ditahan"}
    st.dataframe(pd.DataFrame([{"Barang": x["nama"], "Kategori": x["kategori"], "Biaya": rp(x["biaya"]),
                                "Dana": rp(x["dana"]), "Status": ikon[x["status"]]} for x in hasil]), hide_index=True)
    if any(not x["dikenali"] for x in hasil):
        st.caption("ℹ️ Barang yang tidak dikenali dianggap kebutuhan. Ubah kolom Kategori di langkah 3 bila keliru.")
    with st.expander("Mengapa keputusannya begitu? (jejak aturan)"):
        for x in hasil:
            st.markdown(f"**{x['nama']}**: " + " → ".join(x["jejak"]))
        st.caption("K = klasifikasi, S = skor, U = koreksi pengguna. Alokasi: greedy dengan priority queue (skor tertinggi dulu).")

    st.markdown("#### Proyeksi tabungan")
    satuan, kelipatan = {"Bulan": ("bulan", [1, 3, 6, 12]), "Minggu": ("minggu", [4, 12, 26, 52]),
                         "Hari": ("hari", [7, 30, 90, 365])}[S.periode]
    masuk = st.checkbox(f"Masukkan sisa dana ({rp(sisa_total)}) ke tabungan tiap {S.periode.lower()}", value=False,
                        disabled=sisa_total <= 0)
    per_periode = pot["tabungan"] + (sisa_total if masuk else 0)
    st.write(f"Tabungan per {S.periode.lower()}: **{rp(per_periode)}**" +
             (f" ({rp(pot['tabungan'])} dari pos tabungan + {rp(sisa_total)} sisa)" if masuk else " (hanya dari pos tabungan)"))
    st.dataframe(pd.DataFrame({"Setelah": [f"{n} {satuan}" for n in kelipatan],
                               "Perhitungan": [f"{rp(per_periode)} × {n}" for n in kelipatan],
                               "Total tabungan": [rp(per_periode * n) for n in kelipatan]}), hide_index=True)
    st.caption("Proyeksi mengandaikan pola yang sama berulang tiap periode. Ini bukan uang tambahan: angkanya berasal dari bagian tabungan budgetmu.")

    ringkas = [f"SmartShopper Bot - {S.nama} ({S.status})", f"Budget {S.periode.lower()}: {rp(total)}",
               f"Pembagian: kebutuhan {k}% ({rp(pot['kebutuhan'])}) / tabungan {t}% ({rp(pot['tabungan'])}) / keinginan {w}% ({rp(pot['keinginan'])})",
               f"Sisa dana belum terpakai: {rp(sisa_total)}", ""]
    ringkas += [f"- {x['nama']}: {x['status']} ({rp(x['dana'])} dari {rp(x['biaya'])})" for x in hasil]
    buf = io.StringIO(); wcsv = csv.writer(buf); wcsv.writerow(["barang", "kategori", "biaya", "dana", "status"])
    for x in hasil:
        wcsv.writerow([x["nama"], x["kategori"], x["biaya"], x["dana"], x["status"]])
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Unduh TXT", "\n".join(ringkas), "smartshopperbot.txt", "text/plain")
    d2.download_button("⬇️ Unduh CSV", buf.getvalue(), "smartshopperbot.csv", "text/csv")
    c1, c2 = st.columns(2)
    c1.button("Ubah pembagian", on_click=ke, args=(4,)); c2.button("Mulai ulang", on_click=ulang)
    st.caption("Saran ini bukan nasihat keuangan profesional. Data tidak disimpan. Mendukung SDG 12: konsumsi dan produksi yang bertanggung jawab.")