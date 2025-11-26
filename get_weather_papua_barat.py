# Komputasi Paralel D Project 2: Asyncio
import pandas as pd
import aiohttp
import asyncio
import time
import os
from dotenv import load_dotenv  # untuk membaca .env

# --- Load environment variables ---
load_dotenv()
API_KEY = os.getenv("API_KEY")

BASE_URL = "https://api.weatherapi.com/v1/current.json"
EXCEL_PATH = "papua_barat.xlsx"

async def ambil_cuaca_kecamatan(session, kecamatan):
    """Fetch weather data for a single kecamatan using async HTTP request"""
    start = time.perf_counter()
    try:
        params = {
            "key": API_KEY,
            "q": f"{kecamatan}, Papua Barat, Indonesia",
            "aqi": "no"
        }
        async with session.get(BASE_URL, params=params, timeout=aiohttp.ClientTimeout(total=8)) as response:
            json_data = await response.json()
            data = json_data.get("current", {})
            hasil = (
                data.get("last_updated", "-"),
                data.get("temp_c", "-"),
                data.get("humidity", "-"),
                data.get("condition", {}).get("text", "-"),
                data.get("wind_kph", "-"),
                data.get("wind_dir", "-"),
                data.get("uv", "-")
            )
            durasi = time.perf_counter() - start
            print(f"[{durasi:.2f}s] OK, {kecamatan}")
            return kecamatan, hasil
    except Exception as e:
        durasi = time.perf_counter() - start
        print(f"[{durasi:.2f}s] FAIL, {kecamatan}: {e}")
        return kecamatan, ("Not Found",) * 7

async def ambil_data_cuaca():
    """Main async function to fetch weather data for all kecamatan"""
    try:
        df = pd.read_excel(EXCEL_PATH)
        kolom = df.columns[0]
        kecamatan = df[kolom].dropna().tolist()
        print(f"[>] Baca data kecamatan dari '{EXCEL_PATH}'")
    except Exception as e:
        return print(f"[>] Gagal baca file: {e}")

    t0 = time.time()
    
    # Create aiohttp session and gather all async tasks
    async with aiohttp.ClientSession() as session:
        tasks = [ambil_cuaca_kecamatan(session, k) for k in kecamatan]
        results = await asyncio.gather(*tasks)
    
    # Convert results to dictionary
    hasil = {k: v for k, v in results}

    ok_count = sum(1 for v in hasil.values() if v[0] != "Not Found")
    print(f"[>] Berhasil {ok_count}/{len(kecamatan)} kecamatan, selesai dalam {time.time() - t0:.2f} detik")
    
    kolom_hasil = ["Last Update","Suhu (C)","Kelembapan (%)","Kondisi","Angin (km/h)","Arah Angin","UV Index"]
    final = pd.concat([
        pd.DataFrame({kolom: kecamatan}),
        pd.DataFrame([hasil[k] for k in kecamatan], columns=kolom_hasil)
    ], axis=1)

    try:
        final.to_excel(EXCEL_PATH, index=False)
        print(f"[>] Data ditulis ke '{EXCEL_PATH}'")
    except Exception as e:
        print(f"[>] Gagal simpan: {e}")

if __name__ == "__main__":
    if not API_KEY:
        print("[!] API_KEY tidak ditemukan di file .env")
    else:
        asyncio.run(ambil_data_cuaca())

#### Perbandingan Multithreading vs Asyncio ####
### Multithreading (Sebelum)
# - Menggunakan class `CuacaThread(threading.Thread)`
# - Setiap kecamatan diproses dalam thread terpisah
# - Menggunakan `requests.get()` untuk HTTP request (blocking)
# - Thread di-start dengan `thread.start()` dan di-join dengan `thread.join()`
#### Asyncio (Sesudah)
# - Menggunakan async function `ambil_cuaca_kecamatan()`
# - Setiap kecamatan diproses sebagai coroutine
# - Menggunakan `aiohttp.ClientSession()` untuk HTTP request (non-blocking)
# - Coroutines dijalankan concurrent dengan `asyncio.gather()`