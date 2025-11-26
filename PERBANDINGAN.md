# Perbandingan Multithreading vs Asyncio

## Ringkasan Perubahan

Script telah berhasil dikonversi dari **multithreading** menjadi **asyncio** untuk fetching data cuaca Papua Barat.

## Perbedaan Utama

### 1. **Import Libraries**
- **Multithreading:**
  ```python
  import requests
  import threading
  ```
- **Asyncio:**
  ```python
  import aiohttp
  import asyncio
  ```

### 2. **Struktur Kode**

#### Multithreading (Sebelum)
- Menggunakan class `CuacaThread(threading.Thread)`
- Setiap kecamatan diproses dalam thread terpisah
- Menggunakan `requests.get()` untuk HTTP request (blocking)
- Thread di-start dengan `thread.start()` dan di-join dengan `thread.join()`

#### Asyncio (Sesudah)
- Menggunakan async function `ambil_cuaca_kecamatan()`
- Setiap kecamatan diproses sebagai coroutine
- Menggunakan `aiohttp.ClientSession()` untuk HTTP request (non-blocking)
- Coroutines dijalankan concurrent dengan `asyncio.gather()`

### 3. **Kode Perbandingan**

#### Multithreading:
```python
class CuacaThread(threading.Thread):
    def __init__(self, kecamatan, hasil):
        super().__init__()
        self.kecamatan, self.hasil = kecamatan, hasil

    def run(self):
        r = requests.get(BASE_URL, params={...}, timeout=8)
        data = r.json().get("current", {})
        self.hasil[self.kecamatan] = (...)

# Eksekusi
threads = [CuacaThread(k, hasil) for k in kecamatan]
for t in threads: t.start()
for t in threads: t.join()
```

#### Asyncio:
```python
async def ambil_cuaca_kecamatan(session, kecamatan):
    async with session.get(BASE_URL, params={...}, timeout=...) as response:
        json_data = await response.json()
        data = json_data.get("current", {})
        return kecamatan, (...)

# Eksekusi
async with aiohttp.ClientSession() as session:
    tasks = [ambil_cuaca_kecamatan(session, k) for k in kecamatan]
    results = await asyncio.gather(*tasks)
```

### 4. **Main Function**

#### Multithreading:
```python
if __name__ == "__main__":
    ambil_data_cuaca()
```

#### Asyncio:
```python
if __name__ == "__main__":
    asyncio.run(ambil_data_cuaca())
```

## Keuntungan Asyncio

1. **Lebih Efisien untuk I/O-bound tasks**: Asyncio menggunakan single thread dengan event loop, lebih ringan dibanding multiple threads
2. **Shared State Lebih Aman**: Tidak perlu khawatir tentang race conditions karena hanya satu task yang berjalan pada satu waktu
3. **Resource Usage**: Lebih hemat memory karena coroutines lebih ringan daripada threads
4. **Scalability**: Dapat handle ribuan concurrent connections dengan lebih baik

## Hasil Testing

Script berhasil mengambil data cuaca untuk **87 dari 88 kecamatan** di Papua Barat dalam waktu **~0.62 detik**.

## Dependencies

Pastikan untuk install dependency yang diperlukan:
```bash
pip install -r requirements.txt
```

File `requirements.txt`:
```
pandas
openpyxl
aiohttp
python-dotenv
```

## Cara Menjalankan

```bash
python get_weather_papua_barat.py
```
