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


def laporan_markdown(df: pd.DataFrame, tahun_awal: int, tahun_akhir: int, konflik: pd.DataFrame | None = None, n_teratas: int = 5) -> str:
    """Laporan Markdown: angka utama, negara dengan korban terbanyak, korban per jenis, dan konflik teratas."""
    baris = [f"# Global Conflict Tracker: korban konflik bersenjata {tahun_awal}–{tahun_akhir}", ""]
    r = analisis.ringkasan(df)
    baris += [
        f"- Korban tewas (estimasi terbaik): **{r['korban']:,}** dalam **{r['kejadian']:,}** kejadian di **{r['negara']}** negara",
        f"- Negara dengan korban tertinggi: **{r['negara_tertinggi']}** ({r['korban_tertinggi']:,})",
    ]
    if r["tahun_terburuk"] is not None:
        baris.append(f"- Tahun terburuk: **{r['tahun_terburuk']}** ({r['korban_tahun_terburuk']:,} korban)")
    if df.empty or r["korban"] <= 0:
        baris += ["", "_Tidak ada korban tercatat untuk kombinasi filter ini._"]
        return "\n".join(baris)
    for kalimat in analisis.temuan_cepat(df, konflik):
        baris.append(f"- {kalimat}")
    negara = analisis.top_negara(df, n_teratas)
    baris += ["", "## Negara dengan korban terbanyak", "", "| Negara | Korban | Kejadian |", "|---|---|---|"]
    baris += [f"| {n.negara} | {int(n.korban):,} | {int(n.kejadian):,} |" for n in negara.itertuples()]
    jenis = df.groupby("jenis")["korban"].sum().sort_values(ascending=False, kind="mergesort")
    baris += ["", "## Korban per jenis konflik", "", "| Jenis | Korban | Porsi |", "|---|---|---|"]
    baris += [f"| {nama} | {int(v):,} | {v / r['korban'] * 100:.0f}% |" for nama, v in jenis.items()]
    if konflik is not None and not konflik.empty:
        teratas = analisis.konflik_teratas(konflik, n_teratas)
        baris += ["", "## Konflik dengan korban terbanyak", "", "| Konflik | Jenis | Korban | Periode |", "|---|---|---|---|"]
        baris += [f"| {k.konflik} | {k.jenis} | {int(k.korban):,} | {int(k.tahun_awal)}–{int(k.tahun_akhir)} |" for k in teratas.itertuples()]
    baris += ["", "_Sumber: UCDP GED dan UCDP Candidate (CC BY 4.0); diolah di Global Conflict Tracker._"]
    return "\n".join(baris)


def teks_bagikan(df: pd.DataFrame, tahun_awal: int, tahun_akhir: int, batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum filter saat ini, siap ditempel ke media sosial."""
    r = analisis.ringkasan(df)
    if r["korban"] <= 0:
        return f"Global Conflict Tracker {tahun_awal}–{tahun_akhir}: tidak ada korban tercatat untuk filter ini."
    teks = (
        f"Global Conflict Tracker {tahun_awal}–{tahun_akhir}: {r['korban']:,} orang tewas dalam {r['kejadian']:,} kejadian konflik "
        f"bersenjata di {r['negara']} negara. Tertinggi: {r['negara_tertinggi']} ({r['korban_tertinggi']:,}); tahun terburuk "
        f"{r['tahun_terburuk']}. Sumber UCDP. #konflik #data"
    )
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks
