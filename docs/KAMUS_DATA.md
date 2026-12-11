# 📒 Kamus data · Global Conflict Tracker

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:04 WIB dengan `python -m src.kamus_data`. 3 berkas data, 27 kolom, 75.732 baris. Jenis kolom: 13 angka bulat, 2 angka desimal, 7 kategori, 5 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `grid_kejadian.csv` | 62.580 | 8 | 3 angka bulat, 2 angka desimal, 2 kategori, 1 teks |
| `konflik_tahun.csv` | 8.983 | 8 | 4 angka bulat, 2 kategori, 2 teks |
| `korban_negara_tahun.csv` | 4.169 | 11 | 6 angka bulat, 3 kategori, 2 teks |

## `grid_kejadian.csv`

62.580 baris · 8 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tahun` | angka bulat | 62.580 | 38 | 1989 | 2026 | 1989 · 1990 · 1991 |
| `lat` | angka desimal | 62.580 | 192 | -38 | 69 | -34 · -32.5 · -32 |
| `lon` | angka desimal | 62.580 | 494 | -118 | 156 | 18.5 · 26.5 · 27 |
| `jenis` | kategori | 62.580 | 3 |  |  | Konflik negara · Kekerasan sepihak · Konflik non-negara |
| `negara` | teks | 62.580 | 130 |  |  | Afrika Selatan · Mozambik · Eswatini |
| `status` | kategori | 62.580 | 2 |  |  | final · awal |
| `kejadian` | angka bulat | 62.580 | 364 | 1 | 4104 | 7 · 1 · 2 |
| `korban` | angka bulat | 62.580 | 1.168 | 0 | 230132 | 7 · 1 · 2 |

## `konflik_tahun.csv`

8.983 baris · 8 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `konflik` | teks | 8.983 | 1.904 |  |  | Ethiopia: Government · Ethiopia: Eritrea · Afghanistan: Government |
| `jenis` | kategori | 8.983 | 3 |  |  | Konflik non-negara · Kekerasan sepihak · Konflik negara |
| `tahun` | angka bulat | 8.983 | 38 | 1989 | 2026 | 1989 · 1990 · 1991 |
| `status` | kategori | 8.983 | 2 |  |  | final · awal |
| `kejadian` | angka bulat | 8.983 | 447 | 1 | 17705 | 43 · 10 · 137 |
| `korban` | angka bulat | 8.983 | 1.164 | 0 | 759800 | 18403 · 5930 · 5174 |
| `korban_sipil` | angka bulat | 8.983 | 607 | 0 | 759799 | 2 · 303 · 98 |
| `negara_utama` | teks | 8.983 | 117 |  |  | Etiopia · Afganistan · El Salvador |

## `korban_negara_tahun.csv`

4.169 baris · 11 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `negara` | teks | 4.169 | 130 |  |  | Afganistan · Afrika Selatan · Angola |
| `iso3` | teks | 4.169 | 130 |  |  | AFG · ZAF · AGO |
| `wilayah` | kategori | 4.169 | 5 |  |  | Afrika · Asia · Timur Tengah |
| `tahun` | angka bulat | 4.169 | 38 | 1989 | 2026 | 1989 · 1990 · 1991 |
| `jenis` | kategori | 4.169 | 3 |  |  | Kekerasan sepihak · Konflik negara · Konflik non-negara |
| `status` | kategori | 4.169 | 2 |  |  | final · awal |
| `kejadian` | angka bulat | 4.169 | 459 | 1 | 17855 | 137 · 8 · 37 |
| `korban` | angka bulat | 4.169 | 1.161 | 0 | 770581 | 5174 · 237 · 57 |
| `korban_min` | angka bulat | 4.169 | 1.120 | 0 | 345833 | 1904 · 237 · 57 |
| `korban_max` | angka bulat | 4.169 | 1.319 | 1 | 1610637 | 17051 · 591 · 88 |
| `korban_sipil` | angka bulat | 4.169 | 618 | 0 | 770580 | 303 · 0 · 57 |
