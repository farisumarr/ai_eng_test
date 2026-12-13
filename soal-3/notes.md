### *The difference between splitting small files and large files is how we manage the flow process*

Saat split small files, kita bisa langsung slice and dice dari data yang ada karena memori kita sanggup untuk menampung proses yang ada. Seperti pada 100k csv. Kita bisa read tables, memori simpan table temporary, dan kita bisa lakukan splitting apapun saat table masih disimpan di memori

Saat splitting large files, kita perlu melakukan chunk atau batch processing, kita perlu memecah flow proses dari read semua, jadi read per batch, lalu dari batch tersebut kita simpan ke variable yang ada di luar loop. Sehingga saat setelah proses, kita bisa mendapatkan insight atau informasi dari file tersebut

Selain itu juga ada metode streaming, dimana memori kita tidak read semua data, tapi 1 row per 1 row. Sehingga saat 1 row selesai dibaca, bisa langsung di-close dan fokus ke row berikutnya (irit memori)


```
===============================
INFO SISTEM
===============================
Waktu eksekusi    : 2026-12-13 17:59:01
OS                : Windows 11 (10.0.26300)
Processor         : AMD Ryzen 5 4600H with Radeon Graphics
Core CPU          : 6 fisik / 12 logical
RAM total         : 15.4 GB (tersedia 3.9 GB saat mulai)
GPU               : AMD Radeon(TM) Graphics, NVIDIA GeForce GTX 1650 -> TIDAK dipakai (pandas & csv jalan di CPU)
Python / pandas   : 3.12.10 / 3.1.2
File data         : customers-2000000.csv (333 MB di disk)
===============================

=== Metode: naive ===
Memori awal       : 68 MB
Ukuran DataFrame di memori: 1338 MB
Waktu             : 10.6 detik
Peak memory       : 1449 MB
Total baris       : 2,000,000
Top 5 negara      : [('Korea', 16240), ('Congo', 16208), ('Jordan', 8428), ('Vietnam', 8388), ('Suriname', 8375)]
Subscriber/tahun  : {'2020': 831045, '2021': 830392, '2022': 338563}
Top 5 company     : [('Bridges Group', 152), ('Conway LLC', 148), ('Cooke and Sons', 147), ('Shields Ltd', 146), ('Oneill Ltd', 146)]

=== Metode: chunk ===
Memori awal       : 68 MB
Waktu             : 7.8 detik
Peak memory       : 211 MB
Total baris       : 2,000,000
Top 5 negara      : [('Korea', 16240), ('Congo', 16208), ('Jordan', 8428), ('Vietnam', 8388), ('Suriname', 8375)]
Subscriber/tahun  : {'2020': 831045, '2021': 830392, '2022': 338563}
Top 5 company     : [('Bridges Group', 152), ('Conway LLC', 148), ('Cooke and Sons', 147), ('Oneill Ltd', 146), ('Shields Ltd', 146)]

=== Metode: stream ===
Memori awal       : 68 MB
Waktu             : 9.6 detik
Peak memory       : 176 MB
Total baris       : 2,000,000
Top 5 negara      : [('Korea', 16240), ('Congo', 16208), ('Jordan', 8428), ('Vietnam', 8388), ('Suriname', 8375)]
Subscriber/tahun  : {'2020': 831045, '2021': 830392, '2022': 338563}
Top 5 company     : [('Bridges Group', 152), ('Conway LLC', 148), ('Cooke and Sons', 147), ('Shields Ltd', 146), ('Oneill Ltd', 146)]
```

Hasil akhir:
- Paling irit memory: Stream
- Paling cepat: Chunk

Kesimpulan:
- if ukuran file × 5–10 masih jauh di bawah RAM, bisa pakai naive. 
- else if mendekati atau melebihi RAM, pakai chunk. 
- else if memori sangat terbatas, pakai stream.