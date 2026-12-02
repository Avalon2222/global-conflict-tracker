"""Laporan dan pemeriksaan kualitas tabel korban konflik.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan tabel negara x tahun, menyusun laporan
Markdown, dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import analisis

JENIS_SAH = {"Konflik negara", "Konflik non-negara", "Kekerasan sepihak"}
STATUS_SAH = {"final", "awal"}


def cek_kualitas(df: pd.DataFrame) -> pd.DataFrame:
    """Pemeriksaan kualitas tabel negara x tahun: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Jumlah baris", len(df), len(df) == 0)
    if df.empty:
        return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])

    kunci = ["negara", "tahun", "jenis"] + (["status"] if "status" in df.columns else [])
    dobel = int(df.duplicated(subset=kunci).sum())
    catat("Baris negara-tahun-jenis ganda", dobel, dobel > 0)

    negara_kosong = int(df["negara"].fillna("").astype(str).str.strip().eq("").sum())
    catat("Negara kosong", negara_kosong, negara_kosong > 0)

    jenis_asing = int((~df["jenis"].isin(JENIS_SAH)).sum())
    catat("Jenis konflik tidak dikenal", jenis_asing, jenis_asing > 0)

    if "status" in df.columns:
        status_asing = int((~df["status"].isin(STATUS_SAH)).sum())
        catat("Status data tidak dikenal", status_asing, status_asing > 0)

    korban = pd.to_numeric(df["korban"], errors="coerce")
    korban_aneh = int((korban.isna() | (korban < 0)).sum())
    catat("Korban kosong atau negatif", korban_aneh, korban_aneh > 0)

    if {"korban_min", "korban_max"} <= set(df.columns):
        kmin = pd.to_numeric(df["korban_min"], errors="coerce")
        kmax = pd.to_numeric(df["korban_max"], errors="coerce")
        luar = int(((korban < kmin) | (korban > kmax)).sum())
        catat("Korban di luar rentang min–max", luar, luar > 0)

    if "korban_sipil" in df.columns:
        sipil = pd.to_numeric(df["korban_sipil"], errors="coerce")
        sipil_lebih = int((sipil > korban).sum())
        catat("Korban sipil melebihi total korban", sipil_lebih, sipil_lebih > 0)

    kejadian = pd.to_numeric(df["kejadian"], errors="coerce")
    tanpa_kejadian = int(((kejadian <= 0) & (korban > 0)).sum())
    catat("Ada korban tetapi nol kejadian", tanpa_kejadian, tanpa_kejadian > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])
