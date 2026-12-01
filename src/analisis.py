"""
analisis.py - Fungsi analisis murni (pandas saja, tanpa Streamlit) agar mudah diuji.

Semua fungsi menerima DataFrame hasil muat_data dan mengembalikan DataFrame/dict baru;
tidak ada yang mengubah input di tempat.
"""

from __future__ import annotations

import pandas as pd

# Ambang UCDP untuk intensitas konflik (per konflik per tahun)
AMBANG_KONFLIK = 25
AMBANG_PERANG = 1000


def filter_data(
    df: pd.DataFrame,
    tahun_awal: int,
    tahun_akhir: int,
    jenis: list[str] | None = None,
    wilayah: list[str] | None = None,
    sertakan_awal: bool = True,
) -> pd.DataFrame:
    """Saring tabel menurut rentang tahun, jenis kekerasan, wilayah, dan status data.

    `sertakan_awal=False` membuang baris berstatus "awal" (data kandidat UCDP
    yang belum melewati tinjauan akhir).
    """
    if tahun_awal > tahun_akhir:
        tahun_awal, tahun_akhir = tahun_akhir, tahun_awal  # rentang terbalik tetap dibaca wajar
    m = (df["tahun"] >= tahun_awal) & (df["tahun"] <= tahun_akhir)
    # Satu teks dibaca sebagai satu pilihan, bukan deretan huruf ("Negara" -> "N", "e", ...).
    if isinstance(jenis, str):
        jenis = [jenis]
    if isinstance(wilayah, str):
        wilayah = [wilayah]
    if jenis:
        m &= df["jenis"].isin(jenis)
    if wilayah and "wilayah" in df.columns:
        m &= df["wilayah"].isin(wilayah)
    if not sertakan_awal:
        m &= df["status"] != "awal"
    return df.loc[m].copy()


def ringkasan(df: pd.DataFrame) -> dict:
    """Angka-angka untuk kartu KPI."""
    if df.empty:
        return {"korban": 0, "kejadian": 0, "negara": 0, "negara_tertinggi": "-", "korban_tertinggi": 0, "tahun_terburuk": None, "korban_tahun_terburuk": 0}
    # mergesort: kalau jumlah korban seri, negara pertama menurut abjad dan tahun paling awal yang
    # dipilih (urutan groupby). Quicksort bawaan memilih salah satunya secara acak.
    per_negara = df.groupby("negara")["korban"].sum().sort_values(ascending=False, kind="mergesort")
    per_tahun = df.groupby("tahun")["korban"].sum().sort_values(ascending=False, kind="mergesort")
    # Kalau semua baris korbannya nol, tidak ada negara atau tahun yang pantas disebut "tertinggi".
    ada_korban = per_negara.iloc[0] > 0
    return {
        "korban": int(df["korban"].sum()),
        "kejadian": int(df["kejadian"].sum()),
        "negara": int(df.loc[df["korban"] > 0, "negara"].nunique()),
        "negara_tertinggi": str(per_negara.index[0]) if ada_korban else "-",
        "korban_tertinggi": int(per_negara.iloc[0]),
        "tahun_terburuk": int(per_tahun.index[0]) if ada_korban else None,
        "korban_tahun_terburuk": int(per_tahun.iloc[0]),
    }


def per_tahun(df: pd.DataFrame, kolom_kelompok: str | None = None) -> pd.DataFrame:
    """Jumlah korban dan kejadian per tahun, opsional dipecah per kolom (jenis/wilayah)."""
    kunci = ["tahun"] + ([kolom_kelompok] if kolom_kelompok else [])
    agg = {"korban": ("korban", "sum"), "kejadian": ("kejadian", "sum")}
    if "korban_min" in df.columns:
        agg["korban_min"] = ("korban_min", "sum")
        agg["korban_max"] = ("korban_max", "sum")
    if "korban_sipil" in df.columns:
        agg["korban_sipil"] = ("korban_sipil", "sum")
    return df.groupby(kunci, as_index=False).agg(**agg).sort_values(kunci).reset_index(drop=True)


METRIK_PERINGKAT = ("korban", "kejadian")


def _cek_metrik(metrik: str) -> None:
    """Metrik selain korban/kejadian dulu gagal sebagai KeyError pandas yang tidak menyebut pilihannya."""
    if metrik not in METRIK_PERINGKAT:
        raise ValueError(f"metrik harus salah satu dari {METRIK_PERINGKAT}, dapat {metrik!r}")


def top_negara(df: pd.DataFrame, n: int = 10, metrik: str = "korban") -> pd.DataFrame:
    """N negara dengan jumlah korban (atau kejadian) terbanyak dalam data yang diberikan.

    Negara baru yang belum punya kode ISO-3 (iso3 kosong saat dibaca dari CSV) tetap ikut dihitung.
    """
    _cek_metrik(metrik)
    g = (
        df.groupby(["negara", "iso3", "wilayah"], as_index=False, dropna=False)
        .agg(korban=("korban", "sum"), kejadian=("kejadian", "sum"))
        .sort_values([metrik, "negara"], ascending=[False, True], kind="mergesort")
        .reset_index(drop=True)
    )
    # Jumlah sama = peringkat sama (1, 2, 2, 4); seri diurutkan menurut nama supaya stabil.
    g["peringkat"] = g[metrik].rank(method="min", ascending=False).astype(int)
    # head(-n) membuang n negara terakhir; batas negatif berarti nol baris.
    return g.head(max(n, 0))


def perubahan_tahunan(df: pd.DataFrame) -> pd.DataFrame:
    """Korban per tahun beserta selisih dan persentase perubahan dari tahun sebelumnya."""
    t = per_tahun(df)[["tahun", "korban", "kejadian"]].copy()
    if not t.empty:
        # Tahun tanpa satu baris pun (misalnya setelah filter jenis) berarti 0 korban, bukan
        # tahun yang dilompati; tanpa ini selisih 2019 -> 2021 tampil sebagai perubahan setahun.
        semua = range(int(t["tahun"].min()), int(t["tahun"].max()) + 1)
        t = t.set_index("tahun").reindex(semua, fill_value=0).rename_axis("tahun").reset_index()
    t["selisih"] = t["korban"].diff()
    sebelumnya = t["korban"].shift(1)
    t["perubahan_pct"] = (t["selisih"] / sebelumnya.where(sebelumnya > 0)) * 100
    return t


def pangsa_sipil(df: pd.DataFrame) -> pd.DataFrame:
    """Persentase korban sipil dari seluruh korban, per tahun."""
    t = per_tahun(df)
    if "korban_sipil" not in t.columns:  # kolom sipil opsional, sama seperti di per_tahun dan peta_negara
        t["korban_sipil"] = float("nan")
    t["pangsa_sipil_pct"] = (t["korban_sipil"] / t["korban"].where(t["korban"] > 0)) * 100
    return t[["tahun", "korban", "korban_sipil", "pangsa_sipil_pct"]]


def kategori_intensitas(korban: int) -> str:
    """Label intensitas mengikuti ambang UCDP: <25 tidak tercatat, 25-999 konflik minor, >=1000 perang."""
    if pd.isna(korban):
        return "Tidak diketahui"
    if korban >= AMBANG_PERANG:
        return "Perang"
    if korban >= AMBANG_KONFLIK:
        return "Konflik minor"
    return "Di bawah ambang"


def peta_negara(df: pd.DataFrame, metrik: str = "korban") -> pd.DataFrame:
    """Satu baris per negara untuk choropleth, lengkap dengan kategori intensitas."""
    _cek_metrik(metrik)
    agg = {"korban": ("korban", "sum"), "kejadian": ("kejadian", "sum")}
    if "korban_sipil" in df.columns:  # sama seperti per_tahun: kolom sipil opsional
        agg["korban_sipil"] = ("korban_sipil", "sum")
    g = df.groupby(["negara", "iso3", "wilayah"], as_index=False, dropna=False).agg(**agg)
    g["intensitas"] = g["korban"].apply(kategori_intensitas)
    g = g[g[metrik] > 0]
    # Seri diurutkan menurut nama negara, sama seperti top_negara, supaya tabel peta tidak acak.
    return g.sort_values([metrik, "negara"], ascending=[False, True], kind="mergesort").reset_index(drop=True)


def profil_negara(negara_tahun: pd.DataFrame, konflik_tahun: pd.DataFrame, negara: str, n_konflik: int = 8) -> dict:
    """Kumpulan tabel untuk tab satu negara: tren per jenis, konflik terbesar, tahun puncak."""
    d = negara_tahun[negara_tahun["negara"] == negara]
    tren = per_tahun(d, "jenis")
    total = per_tahun(d)
    konflik = (
        konflik_tahun[konflik_tahun["negara_utama"] == negara]
        .groupby(["konflik", "jenis"], as_index=False)
        .agg(korban=("korban", "sum"), kejadian=("kejadian", "sum"), tahun_awal=("tahun", "min"), tahun_akhir=("tahun", "max"))
        # Korban sama diurutkan menurut nama (mergesort stabil), bukan acak dari quicksort.
        .sort_values(["korban", "konflik"], ascending=[False, True], kind="mergesort")
        .head(max(n_konflik, 0))
        .reset_index(drop=True)
    )
    # Tahun dengan korban seri: ambil yang paling awal, bukan pilihan acak quicksort.
    puncak = total.sort_values("korban", ascending=False, kind="mergesort").head(1)
    return {
        "tren": tren,
        "total": total,
        "konflik": konflik,
        "korban": int(d["korban"].sum()),
        "kejadian": int(d["kejadian"].sum()),
        "korban_sipil": int(d["korban_sipil"].sum()) if "korban_sipil" in d.columns else 0,
        # Seperti ringkasan(): kalau semua tahun nol korban, tidak ada tahun yang pantas disebut puncak.
        "tahun_puncak": int(puncak["tahun"].iloc[0]) if not puncak.empty and puncak["korban"].iloc[0] > 0 else None,
        "korban_puncak": int(puncak["korban"].iloc[0]) if not puncak.empty else 0,
        "tahun_aktif": int((total["korban"] >= AMBANG_KONFLIK).sum()),
    }


def konflik_teratas(konflik_tahun: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Konflik dengan korban terbanyak dalam data yang diberikan (sudah difilter tahun)."""
    return (
        konflik_tahun.groupby(["konflik", "jenis"], as_index=False)
        .agg(korban=("korban", "sum"), kejadian=("kejadian", "sum"), tahun_awal=("tahun", "min"), tahun_akhir=("tahun", "max"))
        # Korban sama diurutkan menurut nama (mergesort stabil), bukan acak dari quicksort.
        .sort_values(["korban", "konflik"], ascending=[False, True], kind="mergesort")
        .head(max(n, 0))
        .reset_index(drop=True)
    )


def tren_lima_tahun(total_per_tahun: pd.DataFrame, kolom: str = "korban", jendela: int = 5) -> dict:
    """Rata-rata ``kolom`` per tahun di ``jendela`` tahun terakhir vs ``jendela`` tahun sebelumnya.

    Tahun yang tidak ada di tabel (tanpa korban tercatat) dihitung 0, supaya negara yang sudah
    damai beberapa tahun tidak terlihat "stabil". perubahan_pct kosong (None) bila periode lama 0.
    """
    kosong = {"rata_baru": 0.0, "rata_lama": 0.0, "perubahan_pct": None, "tahun_akhir": None}
    if total_per_tahun.empty or jendela < 1:
        return kosong
    seri = total_per_tahun.groupby("tahun")[kolom].sum()
    akhir = int(seri.index.max())
    lengkap = seri.reindex(range(akhir - 2 * jendela + 1, akhir + 1), fill_value=0)
    baru = float(lengkap.iloc[-jendela:].mean())
    lama = float(lengkap.iloc[:jendela].mean())
    return {
        "rata_baru": baru,
        "rata_lama": lama,
        "perubahan_pct": (baru - lama) / lama * 100 if lama > 0 else None,
        "tahun_akhir": akhir,
    }


def saring_teks(tabel: pd.DataFrame, teks: str) -> pd.DataFrame:
    """Baris yang memuat semua kata di ``teks`` (tidak peka huruf besar-kecil) di kolom teks mana pun.

    Dipakai untuk kotak pencarian tabel data: "ukraina negara" menemukan baris Ukraina berjenis konflik negara.
    Kolom angka diabaikan supaya "2022" tidak cocok dengan jumlah korban.
    """
    kata = str(teks or "").lower().split()
    if not kata:
        return tabel.copy()
    kolom_teks = [k for k in tabel.columns if tabel[k].dtype == object or str(tabel[k].dtype) in ("string", "str", "category")]
    if not kolom_teks:
        return tabel.iloc[0:0].copy()
    gabung = tabel[kolom_teks].astype(str).agg(" ".join, axis=1).str.lower()
    topeng = pd.Series(True, index=tabel.index)
    for k in kata:
        topeng &= gabung.str.contains(k, regex=False)
    return tabel[topeng].copy()


def bandingkan_negara(df: pd.DataFrame, negara_a: str, negara_b: str, metrik: str = "korban") -> pd.DataFrame:
    """Korban (atau kejadian) per tahun untuk dua negara berdampingan, satu kolom per negara.

    Tahun tanpa catatan di salah satu negara diisi 0, supaya garisnya bisa dibandingkan tahun demi tahun.
    """
    _cek_metrik(metrik)
    pilih = [negara_a] if negara_a == negara_b else [negara_a, negara_b]
    sub = df[df["negara"].isin(pilih)]
    if sub.empty:
        return pd.DataFrame(columns=pilih)
    t = sub.groupby(["tahun", "negara"])[metrik].sum().unstack("negara").reindex(columns=pilih).fillna(0).astype(int)
    semua = range(int(df["tahun"].min()), int(df["tahun"].max()) + 1)
    return t.reindex(semua, fill_value=0).rename_axis("tahun").rename_axis(None, axis=1)


URUTAN_INTENSITAS = ["Konflik minor", "Perang"]


def konflik_per_intensitas(konflik_tahun: pd.DataFrame) -> pd.DataFrame:
    """Jumlah konflik aktif per tahun, dipecah menjadi konflik minor (25-999 korban) dan perang (>=1.000).

    Dihitung per konflik per tahun seperti definisi UCDP. Konflik yang di bawah ambang 25 korban pada tahun itu
    tidak dihitung. Tahun tanpa konflik aktif tetap muncul dengan nilai 0.
    """
    kolom = ["tahun", *URUTAN_INTENSITAS]
    if konflik_tahun.empty:
        return pd.DataFrame(columns=kolom)
    t = konflik_tahun.groupby(["tahun", "konflik"], as_index=False)["korban"].sum()
    t["intensitas"] = t["korban"].apply(kategori_intensitas)
    t = t[t["intensitas"].isin(URUTAN_INTENSITAS)]
    hasil = t.groupby(["tahun", "intensitas"]).size().unstack("intensitas").reindex(columns=URUTAN_INTENSITAS)
    semua = range(int(konflik_tahun["tahun"].min()), int(konflik_tahun["tahun"].max()) + 1)
    hasil = hasil.reindex(semua).fillna(0).astype(int).rename_axis("tahun").rename_axis(None, axis=1)
    return hasil.reset_index()[kolom]


def temuan_cepat(df: pd.DataFrame, konflik_tahun: pd.DataFrame | None = None) -> list[str]:
    """Beberapa kalimat ringkas untuk data yang sedang difilter: wilayah dan jenis paling mematikan,
    arah perubahan di tahun terakhir, dan konflik dengan korban terbanyak."""
    if df.empty or df["korban"].sum() <= 0:
        return []
    total = df["korban"].sum()
    temuan = []
    wil = df.groupby("wilayah")["korban"].sum().sort_values(ascending=False, kind="mergesort")
    temuan.append(f"Wilayah paling terdampak: **{wil.index[0]}** ({100 * wil.iloc[0] / total:.0f}% korban jiwa).")
    jen = df.groupby("jenis")["korban"].sum().sort_values(ascending=False, kind="mergesort")
    temuan.append(f"Jenis kekerasan paling mematikan: **{jen.index[0]}** ({100 * jen.iloc[0] / total:.0f}%).")
    ubah = perubahan_tahunan(df)
    if len(ubah) >= 2:
        akhir = ubah.iloc[-1]
        pct = akhir["perubahan_pct"]
        if pd.notna(pct):
            arah = "naik" if pct > 0 else "turun" if pct < 0 else "tetap"
            temuan.append(f"Korban di {int(akhir['tahun'])} {arah} {abs(pct):.0f}% dibanding tahun sebelumnya.")
    if konflik_tahun is not None and not konflik_tahun.empty:
        top = konflik_teratas(konflik_tahun, 1)
        if not top.empty and top.loc[0, "korban"] > 0:
            temuan.append(f"Konflik dengan korban terbanyak: **{top.loc[0, 'konflik']}** ({int(top.loc[0, 'korban']):,} jiwa).")
    return temuan
