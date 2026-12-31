# 🌍 Global Conflict Tracker

[![tests](https://github.com/Avalon2222/global-conflict-tracker/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/global-conflict-tracker/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://global-conflict-tracker.streamlit.app)

> Peta dan tren **konflik bersenjata di seluruh dunia** 1989–2026: di mana perang terjadi, seberapa mematikan,
> dan ke mana arahnya. Dibangun dengan Python, pandas, Plotly, dan Streamlit di atas data terbuka
> **UCDP Georeferenced Event Dataset**.

## 🇬🇧 In English

**Is the world getting bloodier?** An interactive tracker of armed conflict worldwide from 1989 to 2026: a choropleth and event map, casualty trends by type of violence and region, and a per-country drill-down, built on 417,968 events from the open UCDP Georeferenced Event Dataset plus UCDP Candidate data for 2026.

- **Map** deaths or events per country, or as 0.5° grid cells colored by type of violence.
- **Trend** casualties over time with low–high uncertainty bands and the civilian share.
- **Drill down** into one country: yearly deaths against the 1,000-death war threshold, and its main conflicts.

**Built with:** Python, pandas, NumPy, Plotly, Streamlit  
**Data:** UCDP Georeferenced Event Dataset and UCDP Candidate Events (Uppsala University)  
**Engineering:** Download → aggregate → visualize → test pipeline, pytest suite with CI on GitHub Actions

*The rest of this README is in Indonesian.*

**🔴 Live demo:** https://global-conflict-tracker.streamlit.app

![Peta utama](docs/screenshots/01_peta.png)

> ℹ️ **Disclaimer.** Seluruh angka berasal dari **UCDP** (Uppsala Conflict Data Program), yang dapat diunduh siapa
> saja tanpa registrasi. Korban jiwa adalah estimasi *best* UCDP dari sumber berita dan laporan, bukan hitungan
> resmi, dan hanya mencakup kematian langsung akibat kekerasan. Data 2026 bersifat awal (Januari–September).
> Proyek ini bersifat edukatif dan portofolio pribadi, tidak berafiliasi dengan lembaga mana pun.

## Latar belakang

Berita konflik datang sepotong-sepotong: hari ini Gaza, besok Sudan, lusa Myanmar. Sulit menjawab pertanyaan
sederhana seperti *apakah dunia sekarang lebih berdarah daripada dua puluh tahun lalu?*, *negara mana yang paling
banyak kehilangan nyawa dalam satu dekade terakhir?*, atau *seberapa besar porsi korban sipil?* UCDP telah mencatat
setiap kejadian kekerasan mematikan sejak 1989 dengan koordinat, tanggal, pihak, dan estimasi korban. Proyek ini
mengubah 434 ribu baris data tersebut menjadi peta dan grafik yang dapat dijelajahi, sekaligus menjadi latihan membangun
*pipeline* data: unduh → agregasi → visualisasi → uji.

## 🚀 Mulai dari sini

**Di mana konflik bersenjata paling mematikan terjadi, dan bagaimana trennya?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **🗺️ Peta**: Lihat sebaran konflik per negara, lalu geser slider tahun untuk melihat satu tahun saja.
2. **📈 Tren**: Bandingkan jumlah korban beberapa negara dari tahun ke tahun.
3. **🔎 Negara**: Pilih satu negara untuk melihat konflik utamanya dan perbandingannya dengan negara lain.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🗺️ Peta | Choropleth korban/kejadian per negara (skala log) atau peta titik per sel grid 0,5° berwarna menurut jenis kekerasan. Slider tahun untuk melihat satu tahun saja, plus peringkat 12 negara teratas |
| 📈 Tren | Area bertumpuk per jenis kekerasan, batang per wilayah, garis untuk N negara teratas, pita ketidakpastian *low–high*, persentase korban sipil, dan tabel 10 konflik paling mematikan |
| 🔎 Negara | Satu negara: KPI, korban per tahun per jenis dengan garis ambang perang (1.000), peta sebaran kejadian, dan daftar konflik utama (nama UCDP) |
| 📋 Data & Sumber | Tiga tabel agregasi, unduh CSV sesuai filter, tautan sumber, dan daftar keterbatasan data |
| 🧭 Cara Kerja | Alur data, definisi tiga jenis kekerasan UCDP, istilah (*best/low/high*, ambang 25 dan 1.000), dan daftar fungsi inti |
| 🎓 Mode belajar | Toggle di sidebar: setiap tab menampilkan expander berisi penjelasan dan potongan kode di balik grafiknya |

Filter sidebar (rentang tahun, jenis kekerasan, wilayah, data awal 2026, ukuran korban/kejadian) berlaku ke semua tab.

![Tren](docs/screenshots/03_tren.png)
![Negara](docs/screenshots/04_negara.png)

**💡 Tips per tab.** Setiap tab menampilkan satu tips singkat tentang apa yang bisa dicoba di sana, bergiliran setiap hari (WIB) sehingga pengunjung yang kembali tetap menemukan hal baru. Semua tips terkumpul di expander **💡 Semua tips** di tab **🧭 Cara Kerja**, dan tipsnya bisa disembunyikan lewat toggle **💡 Tips per tab** di sidebar. Daftarnya ada di `src/panduan.py` dan diperiksa otomatis oleh tes (setiap tab punya tips, tidak ada yang terlalu panjang atau ganda).

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/global-conflict-tracker.git
cd global-conflict-tracker
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jalankan pengujian dengan `python -m pytest tests/ -v` (21 tes).
Data agregasi sudah tersedia di `data/`, jadi aplikasi dapat langsung dijalankan tanpa koneksi ke UCDP.

### Memperbarui data dari UCDP

```bash
python -m src.siapkan_data            # unduh GED (zip 39 MB) + Candidate, lalu bangun ulang 3 CSV
```

Ketika UCDP merilis versi baru (biasanya setiap Juni) cukup ganti `URL_GED` dan `URL_KANDIDAT` di `src/siapkan_data.py`.
File mentah disimpan di `data/raw/` yang diabaikan git.

## Cara kerja (ringkas)

```mermaid
flowchart LR
    A[ucdp.uu.se<br/>GED 26.1 zip + Candidate csv] --> B[src/siapkan_data.py<br/>baca 434 ribu kejadian, terjemahkan nama,<br/>agregasi negara-tahun · grid 0,5° · konflik]
    B --> C[data/*.csv<br/>3 tabel, ~4 MB]
    C --> D[src/muat_data.py<br/>baca + validasi kolom]
    S[Sidebar: tahun, jenis, wilayah, status] --> E
    D --> E[src/analisis.py<br/>filter · ringkasan · per tahun · top negara<br/>perubahan · pangsa sipil · profil negara]
    E --> F[app.py<br/>Plotly: choropleth, scatter_geo, area, bar, line]
```

Logika berada di `src/analisis.py` (pandas murni, tanpa Streamlit, diuji):

| Fungsi | Yang dihitung |
|---|---|
| `filter_data(df, awal, akhir, jenis, wilayah, sertakan_awal)` | Menyaring tabel sesuai sidebar |
| `ringkasan(df)` | Total korban, kejadian, negara terdampak, negara dan tahun terburuk |
| `per_tahun(df, kolom)` | Jumlah per tahun, opsional dipecah per jenis / wilayah / negara |
| `top_negara(df, n, metrik)` | Peringkat negara menurut korban atau kejadian |
| `perubahan_tahunan(df)` | Selisih dan persen perubahan dari tahun sebelumnya |
| `pangsa_sipil(df)` | Persentase korban sipil per tahun |
| `kategori_intensitas(korban)` | Label mengikuti ambang UCDP: < 25, 25–999 (konflik minor), ≥ 1.000 (perang) |
| `profil_negara(negara_tahun, konflik_tahun, negara)` | Semua tabel untuk tab Negara |

## Data

Tiga file CSV di `data/`, seluruhnya diturunkan dari UCDP oleh `src/siapkan_data.py`:

| File | Isi | Baris |
|---|---|---|
| `korban_negara_tahun.csv` | Korban (*best/low/high*), korban sipil, dan kejadian per negara × tahun × jenis kekerasan, 1989–2026 | 4.169 |
| `grid_kejadian.csv` | Kejadian dan korban per sel grid 0,5° × tahun × jenis × negara (untuk peta titik) | 62.580 |
| `konflik_tahun.csv` | Korban per konflik UCDP × tahun, beserta negara utama | 8.983 |

Kolom `status` membedakan `final` (GED 26.1, 1989–2025) dan `awal` (UCDP Candidate, Januari–September 2026).
Definisi, pemetaan nama negara, dan keterbatasan dibahas di [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

## Beberapa hal yang terlihat dari data

Pengamatan pribadi dari dashboard dengan filter bawaan (2000–2026, semua jenis):

1. **Dunia memang lebih berdarah sejak 2021.** Setelah relatif tenang pada 2000-an (sekitar 20–50 ribu korban per
   tahun), angka naik tajam oleh Suriah (2012–2016), lalu melonjak ke rekor pasca-1994 pada 2022 (Tigray dan Ukraina,
   lebih dari 300 ribu korban). 2025 kembali di atas 240 ribu.
2. **Beberapa perang mendominasi.** Dalam rentang 2000–2026, Ukraina, Suriah, Etiopia, dan Afganistan menyumbang
   lebih dari separuh korban. Ini terlihat jelas pada grafik garis negara teratas.
3. **Kekerasan sepihak naik lagi pada 2025**, hampir seluruhnya di Sudan (lebih dari 60 ribu korban); porsi korban
   sipil melonjak ke sekitar 37 persen setelah bertahun-tahun di bawah 25 persen.
4. **Meksiko adalah anomali Amerika:** hampir seluruh korbannya tercatat sebagai konflik non-negara antar kartel,
   bukan perang melawan pemerintah.
5. **Pita low–high melebar justru pada tahun terburuk.** Semakin besar perang, semakin tidak pasti hitungannya.

Angka di sini adalah bahan diskusi, bukan kesimpulan: baca dulu daftar keterbatasan di tab Data & Sumber.

## Struktur repositori

```
global-conflict-tracker/
├── app.py                  # tampilan Streamlit (dibaca dari atas ke bawah)
├── src/
│   ├── siapkan_data.py     # ETL: unduh UCDP -> 3 CSV agregasi
│   ├── negara.py           # nama UCDP -> ISO-3 + nama Indonesia
│   ├── muat_data.py        # baca & validasi CSV
│   └── analisis.py         # fungsi analisis murni pandas (diuji)
├── data/                   # 3 CSV + SUMBER_DATA.md (raw/ diabaikan git)
├── tests/test_analisis.py  # 21 tes pytest
├── docs/
│   ├── BELAJAR.md          # panduan belajar bertahap
│   ├── LATIHAN.md          # latihan beserta kunci jawaban
│   └── screenshots/
└── requirements.txt
```

## Belajar dari proyek ini

Mulailah dari [`docs/BELAJAR.md`](docs/BELAJAR.md) (cara membaca data kejadian UCDP, mengapa diagregasi, choropleth
dan skala log, groupby bertingkat), lalu kerjakan [`docs/LATIHAN.md`](docs/LATIHAN.md). Aktifkan **Mode belajar** di
sidebar agar setiap grafik menampilkan kode di baliknya.

## Rencana pengembangan

- [ ] Animasi tahun pada choropleth (`animation_frame`) agar penyebaran konflik terlihat bergerak.
- [ ] Menambahkan populasi (World Bank) untuk korban per 100 ribu penduduk, bukan hanya angka absolut.
- [ ] Menarik UCDP Candidate bulanan secara otomatis lewat GitHub Actions agar data 2026 selalu segar.
- [ ] Lapisan tambahan dari ACLED (memerlukan registrasi gratis) untuk demonstrasi dan kerusuhan tanpa korban jiwa.
- [ ] Halaman per konflik (bukan per negara) dengan garis waktu pihak yang terlibat.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 🔗 Korelasi dua kolom

Di tab penjelasan ada ekspander **🔗 Korelasi dua kolom**. Pilih satu berkas data lalu satu pasangan kolom angka;
hasilnya diagram pencar dengan garis tren dan dua ukuran sekaligus. **Pearson** mengukur hubungan garis lurus dan mudah
tertarik satu nilai ekstrem, **Spearman** memakai peringkat sehingga lebih tahan. Kalau keduanya jauh berbeda, ringkasannya
mengingatkan untuk melihat grafiknya dulu. Semua pasangan di berkas itu diurutkan dari yang paling erat dan bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.korelasi                                  # berkas dan kolom contoh
python -m src.korelasi data/korban_negara_tahun.csv   # semua pasangan kolom angka
python -m src.korelasi data/korban_negara_tahun.csv kejadian korban
```

Semua logikanya murni di `src/korelasi.py` dan diuji di `tests/test_korelasi.py`. Hanya baris yang kedua kolomnya terisi
yang dihitung, dan jumlah baris yang dilewati selalu disebut. Korelasi tidak membuktikan sebab-akibat: dua kolom bisa
searah hanya karena sama-sama dipengaruhi hal lain, misalnya waktu atau ukuran.

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/korban_negara_tahun.csv korban   # kolom lain di berkas mana pun
python -m src.sebaran data/korban_negara_tahun.csv korban --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/korban_negara_tahun.csv wilayah tahun  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/korban_negara_tahun.csv wilayah tahun total kejadian
python -m src.tabel_silang data/korban_negara_tahun.csv wilayah tahun --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                               # berkas contoh dengan syarat contoh
python -m src.penyaring data/korban_negara_tahun.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/korban_negara_tahun.csv "jenis=Konflik negara" "korban=1000..1000000"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa negara yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/korban_negara_tahun.csv negara   # menurut jumlah baris
python -m src.konsentrasi data/korban_negara_tahun.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `negara` menurut total `kejadian` pada `korban_negara_tahun.csv`, sepuluh teratas.
Tabelnya bisa diunduh sebagai CSV dengan angka mentah (bukan teks berformat).

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/korban_negara_tahun.csv negara "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `kejadian` per tahun pada `korban_negara_tahun.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/korban_negara_tahun.csv tahun --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/korban_negara_tahun.csv --hanya "negara=Sudan"
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2025` dan `2026` pada `korban_negara_tahun.csv`. Tabelnya bisa diunduh sebagai CSV dengan angka
mentah (bukan teks berformat) supaya mudah diolah lagi.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/korban_negara_tahun.csv tahun tahun 2025 2026
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan. Hasil lengkapnya bisa diunduh sebagai CSV.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Indonesia"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/korban_negara_tahun.csv
python -m src.halaman_cetak data/korban_negara_tahun.csv --kolom "negara,iso3,wilayah" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis global-conflict-tracker-semua-tabel.xlsx
python -m src.ekspor_excel --cek global-conflict-tracker-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis global-conflict-tracker-paket-data.zip
python -m src.paket_data --cek global-conflict-tracker-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). Global Conflict Tracker [Perangkat lunak]. GitHub. https://github.com/Avalon2222/global-conflict-tracker. Aplikasi web: https://global-conflict-tracker.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [UCDP Georeferenced Event Dataset (GED) Global version 26.1](https://ucdp.uu.se/downloads/), Uppsala Conflict Data Program. Lisensi: CC BY 4.0
- [UCDP Candidate Events Dataset 2026](https://ucdp.uu.se/downloads/), Uppsala Conflict Data Program. Lisensi: CC BY 4.0

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

Kode: MIT. Data: UCDP GED 26.1 dan UCDP Candidate Events Dataset, CC BY 4.0, Uppsala Conflict Data Program.
Sebutkan UCDP jika memakai ulang datanya.
