"""
Pengujian untuk src/siapkan_data.py (pipeline UCDP mentah -> CSV ringkas).

Data mentah UCDP asli ~270 MB, jadi di sini dipakai beberapa baris tiruan
dengan format kolom yang sama persis.
"""

import pandas as pd
import pytest

from src import siapkan_data


@pytest.fixture
def mentah() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id": [1, 2, 3, 4],
            "year": [2024, 2024, 2024, 2025],
            "type_of_violence": [1, 1, 3, 2],
            "conflict_new_id": [10, 10, 11, 12],
            "conflict_name": ["Ukraina: Rusia", "Ukraina: Rusia", "IS - warga sipil", "Geng A - Geng B"],
            "side_a": ["Government of Russia", "Government of Russia", "IS", "Geng A"],
            "side_b": ["Government of Ukraine", "Government of Ukraine", "Civilians", "Geng B"],
            "latitude": [48.10, 48.20, 34.0, 18.5],
            "longitude": [37.60, 37.70, 43.0, -72.3],
            "country": ["Ukraine", "Ukraine", "Iraq", "Haiti"],
            "region": ["Europe", "Europe", "Middle East", "Americas"],
            "best": [10, 5, 3, 7],
            "high": [12, 6, 4, 9],
            "low": [8, 5, 3, 6],
            "deaths_civilians": [1, 0, 3, 2],
            "status": ["final", "final", "final", "awal"],
        }
    )


def test_rapikan_kejadian_menerjemahkan_kolom(mentah):
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k["negara"].tolist()[:3] == ["Ukraina", "Ukraina", "Irak"]
    assert k["iso3"].tolist() == ["UKR", "UKR", "IRQ", "HTI"]
    assert k["jenis"].tolist() == ["Konflik negara", "Konflik negara", "Kekerasan sepihak", "Konflik non-negara"]
    assert k["korban"].dtype == "int64"
    assert (k["korban_min"] <= k["korban"]).all() and (k["korban"] <= k["korban_max"]).all()


def test_rapikan_kejadian_negara_asing_tetap_lolos(mentah, capsys):
    mentah.loc[3, "country"] = "Negara Fiksi"
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[3, "negara"] == "Negara Fiksi"     # nama asli dipertahankan
    assert k.loc[3, "iso3"] == ""
    assert "Negara Fiksi" in capsys.readouterr().err


def test_agregasi_negara_tahun_menjumlahkan(mentah):
    g = siapkan_data.agregasi_negara_tahun(siapkan_data.rapikan_kejadian(mentah))
    ukr = g[g["iso3"] == "UKR"].iloc[0]
    assert ukr["kejadian"] == 2
    assert ukr["korban"] == 15
    assert ukr["korban_sipil"] == 1
    assert g["korban"].sum() == mentah["best"].sum()  # tidak ada korban yang hilang


def test_agregasi_grid_membulatkan_ke_sel(mentah):
    g = siapkan_data.agregasi_grid(siapkan_data.rapikan_kejadian(mentah), resolusi=0.5)
    ukr = g[g["negara"] == "Ukraina"]
    assert len(ukr) == 1                            # 48.1/37.6 dan 48.2/37.7 masuk sel yang sama
    assert (ukr["lat"].iloc[0], ukr["lon"].iloc[0]) == (48.0, 37.5)
    assert ukr["kejadian"].iloc[0] == 2
    assert g["korban"].sum() == mentah["best"].sum()


def test_agregasi_konflik_negara_utama(mentah):
    g = siapkan_data.agregasi_konflik(siapkan_data.rapikan_kejadian(mentah))
    ukr = g[g["konflik"] == "Ukraina: Rusia"].iloc[0]
    assert ukr["korban"] == 15 and ukr["negara_utama"] == "Ukraina"
    # urut per tahun, lalu korban terbanyak dulu
    assert g["tahun"].is_monotonic_increasing
    assert g[g["tahun"] == 2024]["korban"].tolist() == [15, 3]


def test_rapikan_kejadian_angka_korban_kosong(mentah):
    m = mentah.copy()
    m["deaths_civilians"] = m["deaths_civilians"].astype(float)
    m.loc[0, "deaths_civilians"] = float("nan")
    m.loc[1, "high"] = None
    k = siapkan_data.rapikan_kejadian(m)
    assert k.loc[0, "korban_sipil"] == 0
    assert k.loc[1, "korban_max"] == 5   # high kosong: batas atas minimal sama dengan angka utama
    assert k["korban"].tolist() == [10, 5, 3, 7]


def test_rapikan_kejadian_angka_tak_hingga(mentah, capsys):
    m = mentah.astype({"year": object, "best": object})
    m.loc[0, "year"] = "inf"
    m.loc[1, "best"] = "inf"
    k = siapkan_data.rapikan_kejadian(m)
    assert len(k) == len(mentah) - 1              # baris bertahun inf dilewati, bukan error astype
    assert k["korban"].tolist() == [0, 3, 7]
    assert "1 kejadian tanpa tahun" in capsys.readouterr().err


def test_agregasi_konflik_negara_utama_saat_seri(mentah):
    # Konflik lintas perbatasan: satu kejadian di Ukraina (10 korban), satu di Rusia (2 korban).
    m = mentah.iloc[[0, 1]].copy()
    m.loc[m.index[1], ["country", "best"]] = ["Russia", 2]
    for urutan in (m, m.iloc[::-1]):
        g = siapkan_data.agregasi_konflik(siapkan_data.rapikan_kejadian(urutan))
        assert g.iloc[0]["negara_utama"] == "Ukraina"


def test_baca_kejadian_ambil_kolom_dan_tandai_status(mentah, tmp_path):
    path = tmp_path / "ged.csv"
    mentah.assign(kolom_lain="dibuang").to_csv(path, index=False)
    df = siapkan_data.baca_kejadian(path, "awal")
    assert set(df.columns) == set(siapkan_data.KOLOM) | {"status"}
    assert (df["status"] == "awal").all()
    assert len(df) == len(mentah)


class _Respons:
    def __init__(self, isi: bytes):
        self.content = isi

    def raise_for_status(self):
        pass


def _pasang_unduhan(monkeypatch, isi: bytes) -> list[str]:
    import requests

    diminta: list[str] = []

    def palsu(url, timeout):
        diminta.append(url)
        return _Respons(isi)

    monkeypatch.setattr(requests, "get", palsu)
    return diminta


def test_unduh_pakai_file_lokal_kalau_sudah_ada(monkeypatch, tmp_path):
    diminta = _pasang_unduhan(monkeypatch, b"tidak dipakai")
    tujuan = tmp_path / "ged.csv"
    tujuan.write_text("lama", encoding="utf-8")
    assert siapkan_data.unduh("https://contoh/ged.csv", tujuan) == tujuan
    assert diminta == [] and tujuan.read_text(encoding="utf-8") == "lama"


def test_unduh_ekstrak_dari_zip(monkeypatch, tmp_path):
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("GEDEvent_v25_1.csv", "id,year\n1,2024\n")
        z.writestr("README.txt", "abaikan")
    _pasang_unduhan(monkeypatch, buf.getvalue())
    tujuan = tmp_path / "raw" / "GEDEvent_v25_1.csv"
    siapkan_data.unduh("https://contoh/ged.zip", tujuan)
    assert tujuan.read_text(encoding="utf-8").startswith("id,year")
    assert not (tmp_path / "raw" / "README.txt").exists()


def test_unduh_csv_langsung(monkeypatch, tmp_path):
    _pasang_unduhan(monkeypatch, b"id,year\n2,2026\n")
    tujuan = tmp_path / "kandidat.csv"
    siapkan_data.unduh("https://contoh/kandidat.csv", tujuan)
    assert tujuan.read_bytes() == b"id,year\n2,2026\n"


def _tulis_mentah(df: pd.DataFrame, path) -> None:
    df.drop(columns=["status"]).assign(kolom_lain="x").to_csv(path, index=False)


def test_main_dari_file_lokal(mentah, tmp_path, monkeypatch):
    folder_mentah = tmp_path / "raw"
    folder_mentah.mkdir()
    _tulis_mentah(mentah[mentah["year"] == 2024], folder_mentah / siapkan_data.NAMA_FILE_GED)
    _tulis_mentah(mentah[mentah["year"] == 2025], folder_mentah / siapkan_data.NAMA_FILE_KANDIDAT)
    monkeypatch.setattr("requests.get", lambda *a, **k: pytest.fail("tidak boleh mengunduh"))

    keluar = tmp_path / "keluar"
    siapkan_data.main(["--folder-mentah", str(folder_mentah), "--folder-keluar", str(keluar)])

    negara = pd.read_csv(keluar / "korban_negara_tahun.csv")
    assert negara["korban"].sum() == mentah["best"].sum()
    assert set(negara["status"]) == {"final", "awal"}
    assert (keluar / "grid_kejadian.csv").exists()
    konflik = pd.read_csv(keluar / "konflik_tahun.csv")
    assert set(konflik["tahun"]) == {2024, 2025}


def test_main_tanpa_kandidat(mentah, tmp_path):
    folder_mentah = tmp_path / "raw"
    folder_mentah.mkdir()
    _tulis_mentah(mentah[mentah["year"] == 2024], folder_mentah / siapkan_data.NAMA_FILE_GED)

    siapkan_data.main(["--folder-mentah", str(folder_mentah), "--folder-keluar", str(tmp_path), "--tanpa-kandidat"])

    negara = pd.read_csv(tmp_path / "korban_negara_tahun.csv")
    assert set(negara["tahun"]) == {2024}
    assert set(negara["status"]) == {"final"}


def test_unduh_pakai_file_lokal(tmp_path, monkeypatch):
    f = tmp_path / "sudah_ada.csv"
    f.write_text("isi")
    monkeypatch.setattr("requests.get", lambda *a, **k: pytest.fail("tidak boleh mengunduh"))
    assert siapkan_data.unduh("https://contoh/sudah_ada.csv", f) == f


def test_unduh_ekstrak_zip(tmp_path, monkeypatch):
    import io
    import zipfile

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("ged.csv", "a,b\n1,2\n")

    class Respons:
        content = buf.getvalue()

        def raise_for_status(self):
            pass

    monkeypatch.setattr("requests.get", lambda *a, **k: Respons())
    hasil = siapkan_data.unduh("https://contoh/ged.zip", tmp_path / "raw" / "ged.csv")
    assert hasil.read_text() == "a,b\n1,2\n"


def test_rapikan_kejadian_jenis_tak_dikenal_tidak_hilang(mentah, capsys):
    mentah.loc[3, "type_of_violence"] = 9
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[3, "jenis"] == "Tidak diketahui"
    assert "type_of_violence" in capsys.readouterr().err
    g = siapkan_data.agregasi_negara_tahun(k)
    assert g["korban"].sum() == mentah["best"].sum()      # tidak ada korban yang terbuang di groupby


@pytest.mark.parametrize("resolusi", [0, -0.5])
def test_agregasi_grid_tolak_resolusi_tidak_positif(mentah, resolusi):
    k = siapkan_data.rapikan_kejadian(mentah)
    with pytest.raises(ValueError, match="resolusi"):
        siapkan_data.agregasi_grid(k, resolusi)


def test_wilayah_kosong_tidak_menghilangkan_korban(mentah):
    mentah.loc[2, "region"] = None
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[2, "wilayah"] == "Tidak diketahui"
    g = siapkan_data.agregasi_negara_tahun(k)
    assert g["korban"].sum() == mentah["best"].sum()


def test_konflik_tanpa_nama_tetap_masuk_agregasi(mentah):
    mentah.loc[3, "conflict_name"] = None
    g = siapkan_data.agregasi_konflik(siapkan_data.rapikan_kejadian(mentah))
    assert g["korban"].sum() == mentah["best"].sum()
    assert "(tanpa nama)" in set(g["konflik"])


def test_kejadian_tanpa_tahun_dilewati(mentah, capsys):
    mentah["year"] = mentah["year"].astype(float)
    mentah.loc[1, "year"] = None
    k = siapkan_data.rapikan_kejadian(mentah)
    assert len(k) == 3
    assert k["tahun"].dtype.kind == "i"
    assert "tanpa tahun" in capsys.readouterr().err


def test_unduh_ulang_kalau_file_lokal_kosong(monkeypatch, tmp_path):
    diminta = _pasang_unduhan(monkeypatch, b"id,year\n3,2025\n")
    tujuan = tmp_path / "kandidat.csv"
    tujuan.write_bytes(b"")
    siapkan_data.unduh("https://contoh/kandidat.csv", tujuan)
    assert diminta == ["https://contoh/kandidat.csv"]
    assert tujuan.read_bytes() == b"id,year\n3,2025\n"


def test_rapikan_kejadian_koordinat_teks_rusak(mentah):
    df = mentah.astype({"latitude": object, "longitude": object})
    df.loc[0, "latitude"] = "n/a"
    df.loc[1, "longitude"] = ""
    hasil = siapkan_data.rapikan_kejadian(df)
    assert len(hasil) == 4
    assert pd.isna(hasil.loc[0, "lat"]) and pd.isna(hasil.loc[1, "lon"])
    assert hasil.loc[2, "lat"] == 34.0


def test_rapikan_kejadian_negara_kosong_tidak_hilang(mentah):
    mentah.loc[3, "country"] = None
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[3, "negara"] == "Tidak diketahui"
    g = siapkan_data.agregasi_negara_tahun(k)
    assert g["korban"].sum() == mentah["best"].sum()


def test_rapikan_kejadian_wilayah_berspasi_tetap_diterjemahkan(mentah):
    mentah["region"] = mentah["region"].astype(object)
    mentah.loc[0, "region"] = " Europe "
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[0, "wilayah"] == k.loc[1, "wilayah"]


def test_rapikan_kejadian_nama_konflik_spasi(mentah):
    mentah.loc[2, "conflict_name"] = "   "
    mentah.loc[0, "conflict_name"] = "Ukraina: Rusia "
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[2, "konflik"] == "(tanpa nama)"
    assert k.loc[0, "konflik"] == k.loc[1, "konflik"]


def test_rapikan_kejadian_kolom_teks_kosong_semua(mentah):
    # Kolom yang seluruhnya kosong dibaca read_csv sebagai float, bukan teks.
    mentah["region"] = float("nan")
    mentah["conflict_name"] = float("nan")
    k = siapkan_data.rapikan_kejadian(mentah)
    assert set(k["wilayah"]) == {"Tidak diketahui"}
    assert set(k["konflik"]) == {"(tanpa nama)"}
    assert siapkan_data.agregasi_negara_tahun(k)["korban"].sum() == mentah["best"].sum()


def test_agregasi_grid_buang_koordinat_tak_hingga(mentah):
    k = siapkan_data.rapikan_kejadian(mentah)
    k.loc[0, "lat"] = float("inf")
    k.loc[1, "lon"] = float("-inf")
    g = siapkan_data.agregasi_grid(k)
    assert g["lat"].abs().max() <= 90
    assert g["lon"].abs().max() <= 180
    assert g["kejadian"].sum() == 2


def test_kejadian_tahun_pecahan_dilewati(mentah, capsys):
    mentah["year"] = mentah["year"].astype(float)
    mentah.loc[0, "year"] = 2023.5
    k = siapkan_data.rapikan_kejadian(mentah)
    assert len(k) == 3
    assert 2023 not in k["tahun"].tolist()
    assert "tanpa tahun" in capsys.readouterr().err


def test_kode_kekerasan_berupa_teks_tetap_dikenali(mentah, capsys):
    mentah["type_of_violence"] = ["1", "1", "3", "x"]
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k["jenis"].tolist()[:3] == ["Konflik negara", "Konflik negara", "Kekerasan sepihak"]
    assert k["jenis"].iloc[3] == "Tidak diketahui"


def test_rapikan_kejadian_koordinat_di_luar_jangkauan_jadi_nan(mentah):
    mentah.loc[0, "latitude"] = 95.0      # lintang tertukar dengan bujur
    mentah.loc[1, "longitude"] = -200.0
    k = siapkan_data.rapikan_kejadian(mentah)
    assert pd.isna(k.loc[0, "lat"]) and pd.isna(k.loc[1, "lon"])
    assert k.loc[2, "lat"] == 34.0
    grid = siapkan_data.agregasi_grid(k)
    assert grid["lat"].abs().max() <= 90 and grid["lon"].abs().max() <= 180
    assert len(grid) == 2


def test_rapikan_kejadian_rentang_korban_memuat_angka_utama(mentah):
    mentah["high"] = mentah["high"].astype(object)
    mentah.loc[0, "high"] = None       # sel kosong di rilis Candidate
    mentah.loc[1, "low"] = 9           # low di atas best
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[0, "korban_max"] == 10
    assert k.loc[1, "korban_min"] == 5
    assert (k["korban_min"] <= k["korban"]).all() and (k["korban"] <= k["korban_max"]).all()


def test_rapikan_kejadian_korban_sipil_dibatasi_total(mentah, capsys):
    mentah["best"] = mentah["best"].astype(object)
    mentah.loc[2, "best"] = None       # best kosong -> 0, tetapi deaths_civilians 3
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k.loc[2, "korban"] == 0 and k.loc[2, "korban_sipil"] == 0
    assert k.loc[0, "korban_sipil"] == 1
    assert (k["korban_sipil"] <= k["korban"]).all()
    assert "korban sipil melebihi total" in capsys.readouterr().err


def test_rapikan_kejadian_negara_kosong_diberi_label(mentah):
    mentah.loc[1, "country"] = ""
    mentah.loc[2, "country"] = "   "
    k = siapkan_data.rapikan_kejadian(mentah)
    assert k["negara"].tolist() == ["Ukraina", "Tidak diketahui", "Tidak diketahui", "Haiti"]
