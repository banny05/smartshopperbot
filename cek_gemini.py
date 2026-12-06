"""Diagnosis koneksi Gemini untuk SmartShopper Bot.
Letakkan di folder yang sama dengan app.py, lalu jalankan dari folder itu:  python cek_gemini.py
Skrip ini menampilkan error asli yang biasanya disembunyikan oleh core/ai.py."""
import json
import os
import urllib.error
import urllib.request

from core.util import ambil_rahasia, muat_env

print("Folder kerja :", os.getcwd())
print("File .env ada:", os.path.exists(".env"))
muat_env()

kunci = ambil_rahasia("GEMINI_API_KEY")
if not kunci:
    print("\n[GAGAL] GEMINI_API_KEY tidak terbaca.")
    print("Cek: (1) file bernama persis .env (bukan .env.txt atau .env.example),")
    print("     (2) isinya  GEMINI_API_KEY=kunci  tanpa spasi dan tanpa tanda kutip berlebih,")
    print("     (3) skrip/app dijalankan dari folder yang berisi .env.")
    raise SystemExit(1)

print("Kunci terbaca: %s...%s (panjang %d)" % (kunci[:4], kunci[-3:], len(kunci)))
model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
print("Model        :", model)


def coba(judul, isi):
    url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model
    req = urllib.request.Request(
        url, data=json.dumps(isi).encode(),
        headers={"content-type": "application/json", "x-goog-api-key": kunci})
    print("\n--- %s ---" % judul)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            data = json.load(r)
        bagian = data["candidates"][0]["content"]["parts"]
        print("[OK] Balasan:", "".join(p.get("text", "") for p in bagian)[:300])
    except urllib.error.HTTPError as e:
        print("[GAGAL] HTTP", e.code)
        print(e.read().decode("utf-8", "replace")[:800])
    except Exception as e:
        print("[GAGAL]", type(e).__name__, e)
        print("Kemungkinan: tidak ada internet, atau jaringan memblokir generativelanguage.googleapis.com")
    except BaseException as e:  # noqa
        print("[GAGAL]", e)


coba("Tes 1: panggilan biasa",
     {"contents": [{"parts": [{"text": "Balas hanya kata: siap"}]}],
      "generationConfig": {"maxOutputTokens": 50}})

coba("Tes 2: dengan Google Search (dipakai untuk harga)",
     {"contents": [{"parts": [{"text": 'Cari harga satuan terbaru di Yogyakarta (rupiah) untuk ["beras"]. '
                                       'Jawab hanya JSON array [{"nama": "...", "harga": 15000}]'}]}],
      "tools": [{"google_search": {}}],
      "generationConfig": {"maxOutputTokens": 600}})