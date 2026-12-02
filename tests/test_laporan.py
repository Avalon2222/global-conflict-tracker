"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import laporan
from tests.test_analisis import df_kecil  # noqa: F401  (fixture)


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def test_cek_kualitas_data_kecil_bersih(df_kecil):
    hasil = _idx(laporan.cek_kualitas(df_kecil))
    assert hasil.loc["Jumlah baris", "nilai"] == "6"
    assert (hasil["status"] == "ok").all(), hasil[hasil["status"] != "ok"]


def test_cek_kualitas_menangkap_masalah(df_kecil):
    rusak = df_kecil.copy()
    rusak.loc[1, ["tahun", "jenis"]] = [2020, "Konflik negara"]  # sama dengan baris 0 -> ganda
    rusak.loc[2, "negara"] = ""
    rusak.loc[3, "jenis"] = "Perang dingin"
    rusak.loc[4, "status"] = "draf"
    rusak.loc[5, "korban"] = -1
    rusak.loc[0, "korban"] = 1000  # di atas korban_max 150
    rusak.loc[2, "korban_sipil"] = 999
    rusak.loc[3, "kejadian"] = 0
    hasil = _idx(laporan.cek_kualitas(rusak))
    assert hasil.loc["Baris negara-tahun-jenis ganda", "nilai"] == "1"
    assert hasil.loc["Negara kosong", "status"] == "perhatian"
    assert hasil.loc["Jenis konflik tidak dikenal", "nilai"] == "1"
    assert hasil.loc["Status data tidak dikenal", "nilai"] == "1"
    assert hasil.loc["Korban kosong atau negatif", "nilai"] == "1"
    assert hasil.loc["Korban di luar rentang min–max", "nilai"] == "2"  # baris 0 (1000 > 150) dan baris 5 (-1 < 0)
    assert hasil.loc["Korban sipil melebihi total korban", "nilai"] == "2"  # baris 2 (999 > 50) dan baris 5 (0 > -1)
    assert hasil.loc["Ada korban tetapi nol kejadian", "nilai"] == "1"


def test_cek_kualitas_kosong(df_kecil):
    hasil = laporan.cek_kualitas(df_kecil.iloc[0:0])
    assert len(hasil) == 1 and hasil.iloc[0]["status"] == "perhatian"


def test_laporan_markdown_lengkap(df_kecil):
    teks = laporan.laporan_markdown(df_kecil, 2020, 2021)
    assert teks.startswith("# Global Conflict Tracker: korban konflik bersenjata 2020–2021")
    assert "Korban tewas (estimasi terbaik): **1,720** dalam **43** kejadian di **2** negara" in teks
    assert "Negara dengan korban tertinggi: **A** (1,650)" in teks
    assert "Tahun terburuk: **2021**" in teks
    assert "| A | 1,650 | 35 |" in teks
    assert "| Konflik negara |" in teks and "## Konflik dengan korban terbanyak" not in teks


def test_laporan_markdown_dengan_konflik_dan_kosong(df_kecil):
    konflik = pd.DataFrame({"konflik": ["A: Pemerintah", "B: Milisi"], "jenis": ["Konflik negara", "Konflik non-negara"],
                            "negara_utama": ["A", "B"], "tahun": [2021, 2020], "korban": [1500, 30], "kejadian": [20, 3], "status": ["final", "final"]})
    teks = laporan.laporan_markdown(df_kecil, 2020, 2021, konflik)
    assert "| A: Pemerintah | Konflik negara | 1,500 | 2021–2021 |" in teks
    kosong = laporan.laporan_markdown(df_kecil.iloc[0:0], 2020, 2021)
    assert "Korban tewas (estimasi terbaik): **0**" in kosong and "Tidak ada korban tercatat" in kosong


def test_teks_bagikan_lengkap_dan_dipotong(df_kecil):
    teks = laporan.teks_bagikan(df_kecil, 2020, 2021)
    assert teks.startswith("Global Conflict Tracker 2020–2021: 1,720 orang tewas dalam 43 kejadian konflik bersenjata di 2 negara.")
    assert "Tertinggi: A (1,650); tahun terburuk 2021." in teks
    assert teks.endswith("#konflik #data") and len(teks) <= 280
    pendek = laporan.teks_bagikan(df_kecil, 2020, 2021, batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_kosong(df_kecil):
    assert "tidak ada korban tercatat" in laporan.teks_bagikan(df_kecil.iloc[0:0], 2020, 2021)
