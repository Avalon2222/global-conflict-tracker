"""
siapkan_data.py - Mengubah data mentah UCDP GED menjadi CSV ringkas di folder data/.

Data mentah UCDP berukuran ~270 MB (lebih dari 400 ribu kejadian), terlalu besar
untuk disimpan di repositori. Skrip ini mengagregasinya menjadi tiga tabel kecil:

  data/korban_negara_tahun.csv   korban per negara x tahun x jenis kekerasan
  data/grid_kejadian.csv         kejadian per sel grid 0,5 derajat x tahun x jenis (untuk peta)
  data/konflik_tahun.csv         korban per konflik (pasangan pihak) x tahun

Cara pakai:
    python -m src.siapkan_data                 # unduh dari ucdp.uu.se lalu olah
    python -m src.siapkan_data --folder-mentah data/raw   # pakai file yang sudah diunduh
    python -m src.siapkan_data --folder-keluar /tmp/uji   # tulis CSV ke folder lain (data/ tidak tersentuh)

Sumber (tanpa registrasi):
  - GED 26.1 (final, 1989-2025): https://ucdp.uu.se/downloads/ged/ged261-csv.zip
  - UCDP Candidate (awal, 2026):  https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_01_26_09.csv
"""

from __future__ import annotations

import argparse
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.negara import JENIS_KEKERASAN, WILAYAH_ID, iso3, nama_indonesia

URL_GED = "https://ucdp.uu.se/downloads/ged/ged261-csv.zip"
URL_KANDIDAT = "https://ucdp.uu.se/downloads/candidateged/GEDEvent_v26_01_26_09.csv"
NAMA_FILE_GED = "GEDEvent_v26_1.csv"
NAMA_FILE_KANDIDAT = "GEDEvent_v26_01_26_09.csv"
FOLDER_DATA = Path(__file__).resolve().parent.parent / "data"
RESOLUSI_GRID = 0.5  # derajat

KOLOM = [
    "id", "year", "type_of_violence", "conflict_new_id", "conflict_name",
    "side_a", "side_b", "latitude", "longitude", "country", "region",
    "best", "high", "low", "deaths_civilians",
]


def unduh(url: str, tujuan: Path) -> Path:
    """Unduh file jika belum ada di folder mentah."""
    import requests  # impor di sini agar modul tetap ringan saat diuji

    tujuan.parent.mkdir(parents=True, exist_ok=True)
    # File 0 byte = sisa unduhan yang gagal/terputus; jangan dipakai ulang, unduh lagi.
    if tujuan.exists() and tujuan.stat().st_size > 0:
        print(f"  pakai file lokal {tujuan}")
        return tujuan
    print(f"  mengunduh {url} ...")
    r = requests.get(url, timeout=600)
    r.raise_for_status()
    if url.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            z.extract(tujuan.name, tujuan.parent)
    else:
        tujuan.write_bytes(r.content)
    return tujuan


def baca_kejadian(path: Path, status: str) -> pd.DataFrame:
    """Baca CSV UCDP, ambil kolom yang diperlukan, tambahkan kolom status."""
    df = pd.read_csv(path, usecols=KOLOM, low_memory=False)
    df["status"] = status
    return df


def _bilangan(kolom: pd.Series) -> pd.Series:
    """Kolom jumlah korban -> int. Sel kosong (sering muncul di rilis Candidate) dihitung 0,
    bukan membuat astype(int) gagal untuk seluruh file."""
    angka = pd.to_numeric(kolom, errors="coerce")
    # "inf" lolos fillna lalu membuat astype(int) gagal; perlakukan seperti sel rusak.
    return angka.where(np.isfinite(angka), 0).astype(int)


def _koordinat(kolom: pd.Series, batas: float) -> pd.Series:
    """Koordinat sebagai angka; teks rusak dan nilai di luar ±batas jadi NaN."""
    angka = pd.to_numeric(kolom, errors="coerce")
    return angka.where(angka.abs() <= batas)


def rapikan_kejadian(df: pd.DataFrame) -> pd.DataFrame:
    """Terjemahkan kode/nama UCDP ke kolom berbahasa Indonesia yang dipakai aplikasi."""
    # Baris tanpa tahun tidak bisa diletakkan di linimasa; buang dengan peringatan, jangan
    # sampai astype(int) menggagalkan seluruh file.
    tahun = pd.to_numeric(df["year"], errors="coerce")
    tahun = tahun.where(np.isfinite(tahun))  # tahun "inf" sama rusaknya dengan sel kosong
    # Tahun pecahan (2023.5) juga rusak; astype(int) dulu diam-diam memotongnya jadi 2023.
    tahun = tahun.where(tahun % 1 == 0)
    if tahun.isna().any():
        print(f"  PERINGATAN: {int(tahun.isna().sum())} kejadian tanpa tahun dilewati", file=sys.stderr)
        df = df[tahun.notna()]
        tahun = tahun[tahun.notna()]
    # " Europe" dari ekspor yang tidak rapi tetap diterjemahkan, tidak jadi wilayah tersendiri.
    # astype("string"): kolom yang seluruhnya kosong dibaca pandas sebagai float, dan .str gagal.
    wilayah = df["region"].astype("string").str.strip()
    out = pd.DataFrame(
        {
            "tahun": tahun.astype(int),
            "negara_ucdp": df["country"],
            # Negara kosong diberi label; kalau NaN, groupby di agregasi membuang korbannya diam-diam.
            # Nama yang hanya spasi ("", "  ") lolos dari fillna dan jadi negara tanpa nama di tabel.
            "negara": df["country"].map(nama_indonesia).astype("string").str.strip().replace("", None).fillna("Tidak diketahui"),
            "iso3": df["country"].map(iso3),
            # Wilayah kosong diberi label: groupby di agregasi membuang baris NaN beserta korbannya.
            "wilayah": wilayah.map(WILAYAH_ID).fillna(wilayah).fillna("Tidak diketahui"),
            # Kode dibaca sebagai angka dulu: satu sel teks membuat seluruh kolom jadi teks ("1"),
            # dan "1" tidak cocok dengan kunci 1 sehingga semua kejadian jadi "Tidak diketahui".
            "jenis": pd.to_numeric(df["type_of_violence"], errors="coerce").map(JENIS_KEKERASAN),
            # Konflik tanpa nama tetap dihitung di tabel konflik, tidak dibuang groupby.
            # Nama yang hanya berisi spasi juga dihitung tanpa nama, bukan jadi konflik "kosong".
            "konflik": df["conflict_name"].astype("string").str.strip().replace("", None).fillna("(tanpa nama)"),
            "pihak_a": df["side_a"],
            "pihak_b": df["side_b"],
            # Koordinat berupa teks rusak (mis. "n/a") jadi NaN, bukan menggagalkan seluruh file.
            # Lintang di luar ±90 atau bujur di luar ±180 (kolom tertukar) bukan titik di Bumi;
            # dulu lolos ke grid dan jadi titik di luar peta.
            "lat": _koordinat(df["latitude"], 90),
            "lon": _koordinat(df["longitude"], 180),
            "korban": _bilangan(df["best"]),
            "korban_min": _bilangan(df["low"]),
            "korban_max": _bilangan(df["high"]),
            "korban_sipil": _bilangan(df["deaths_civilians"]),
            "status": df["status"],
        }
    )
    # Rentang low-high yang tidak memuat best (sel high kosong jadi 0, atau low > best di rilis
    # Candidate) membuat pita ketidakpastian di grafik lebih sempit dari angka utamanya sendiri.
    out["korban_min"] = np.minimum(out["korban_min"], out["korban"])
    out["korban_max"] = np.maximum(out["korban_max"], out["korban"])
    # Korban sipil adalah bagian dari total; kalau lebih besar (sel best kosong di rilis Candidate),
    # muat_data menolak seluruh file dan persen sipil di dasbor tembus 100%.
    lebih = out["korban_sipil"] > out["korban"]
    if lebih.any():
        print(f"  PERINGATAN: {int(lebih.sum())} kejadian korban sipil melebihi total, dibatasi", file=sys.stderr)
        out["korban_sipil"] = np.minimum(out["korban_sipil"], out["korban"])
    # Kode kekerasan baru/tak dikenal jangan sampai jadi NaN: groupby membuang baris NaN diam-diam.
    jenis_asing = sorted(df.loc[out["jenis"].isna(), "type_of_violence"].unique().tolist())
    if jenis_asing:
        print(f"  PERINGATAN: kode type_of_violence tidak dikenal -> {jenis_asing}", file=sys.stderr)
        out["jenis"] = out["jenis"].fillna("Tidak diketahui")
    tanpa_iso = sorted(out.loc[out["iso3"] == "", "negara_ucdp"].unique())
    if tanpa_iso:
        print(f"  PERINGATAN: negara tanpa kode ISO-3 -> {tanpa_iso}", file=sys.stderr)
    return out


def agregasi_negara_tahun(k: pd.DataFrame) -> pd.DataFrame:
    """Satu baris per negara x tahun x jenis kekerasan."""
    g = (
        k.groupby(["negara", "iso3", "wilayah", "tahun", "jenis", "status"], as_index=False)
        .agg(
            kejadian=("korban", "size"),
            korban=("korban", "sum"),
            korban_min=("korban_min", "sum"),
            korban_max=("korban_max", "sum"),
            korban_sipil=("korban_sipil", "sum"),
        )
        .sort_values(["tahun", "negara", "jenis"])
    )
    return g


def agregasi_grid(k: pd.DataFrame, resolusi: float = RESOLUSI_GRID) -> pd.DataFrame:
    """Kejadian dibulatkan ke sel grid agar peta ringan tetapi polanya tetap terlihat."""
    if not resolusi > 0:
        raise ValueError(f"resolusi grid harus lebih dari 0, dapat {resolusi}")
    # Koordinat tak hingga lolos dari groupby (beda dengan NaN) dan jadi titik di luar peta.
    k = k[np.isfinite(k["lat"]) & np.isfinite(k["lon"])]
    sel = k.assign(
        lat=(k["lat"] / resolusi).round() * resolusi,
        lon=(k["lon"] / resolusi).round() * resolusi,
    )
    g = (
        sel.groupby(["tahun", "lat", "lon", "jenis", "negara", "status"], as_index=False)
        .agg(kejadian=("korban", "size"), korban=("korban", "sum"))
        .sort_values(["tahun", "lat", "lon"])
    )
    g["lat"] = g["lat"].round(2)
    g["lon"] = g["lon"].round(2)
    return g


def agregasi_konflik(k: pd.DataFrame) -> pd.DataFrame:
    """Korban per konflik (nama konflik UCDP) per tahun, beserta negara dengan kejadian terbanyak."""
    g = (
        k.groupby(["konflik", "jenis", "tahun", "status"], as_index=False)
        .agg(kejadian=("korban", "size"), korban=("korban", "sum"), korban_sipil=("korban_sipil", "sum"))
    )
    # Jumlah kejadian seri (konflik lintas perbatasan): pilih yang korbannya lebih banyak, lalu
    # nama negara, supaya hasilnya tidak bergantung pada urutan baris di file mentah.
    negara_utama = (
        k.groupby(["konflik", "tahun", "negara"]).agg(n=("korban", "size"), korban=("korban", "sum")).reset_index()
        .sort_values(["n", "korban", "negara"], ascending=[False, False, True], kind="mergesort")
        .drop_duplicates(["konflik", "tahun"])[["konflik", "tahun", "negara"]]
        .rename(columns={"negara": "negara_utama"})
    )
    return g.merge(negara_utama, on=["konflik", "tahun"], how="left").sort_values(["tahun", "korban"], ascending=[True, False])


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--folder-mentah", default=str(FOLDER_DATA / "raw"), help="tempat file UCDP mentah disimpan")
    ap.add_argument("--folder-keluar", default=str(FOLDER_DATA), help="tempat menulis 3 CSV hasil agregasi")
    ap.add_argument("--tanpa-kandidat", action="store_true", help="lewati data kandidat 2026")
    args = ap.parse_args(argv)
    mentah = Path(args.folder_mentah)
    keluar = Path(args.folder_keluar)
    keluar.mkdir(parents=True, exist_ok=True)

    print("1/4 Menyiapkan file mentah")
    ged = unduh(URL_GED, mentah / NAMA_FILE_GED)
    bagian = [rapikan_kejadian(baca_kejadian(ged, "final"))]
    if not args.tanpa_kandidat:
        kandidat = unduh(URL_KANDIDAT, mentah / NAMA_FILE_KANDIDAT)
        bagian.append(rapikan_kejadian(baca_kejadian(kandidat, "awal")))
    k = pd.concat(bagian, ignore_index=True)
    print(f"  total {len(k):,} kejadian, {k['tahun'].min()}-{k['tahun'].max()}")

    print("2/4 Agregasi per negara-tahun")
    agregasi_negara_tahun(k).to_csv(keluar / "korban_negara_tahun.csv", index=False)
    print("3/4 Agregasi grid untuk peta")
    agregasi_grid(k).to_csv(keluar / "grid_kejadian.csv", index=False)
    print("4/4 Agregasi per konflik")
    agregasi_konflik(k).to_csv(keluar / "konflik_tahun.csv", index=False)
    for f in ("korban_negara_tahun.csv", "grid_kejadian.csv", "konflik_tahun.csv"):
        p = keluar / f
        with open(p, encoding="utf-8") as isi:
            baris = sum(1 for _ in isi) - 1
        print(f"  {f}: {baris:,} baris, {p.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
