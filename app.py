"""
app.py - Global Conflict Tracker
================================
Jalankan dengan:   streamlit run app.py

Alur besar file ini (baca dari atas ke bawah):
  1. Import library + konfigurasi halaman
  2. Muat data (CSV hasil agregasi UCDP di folder data/)
  3. Sidebar: rentang tahun, jenis kekerasan, wilayah, data awal 2026
  4. Saring data (src/analisis.py)
  5. Tampilkan: angka ringkasan -> tab peta / tren / negara / data / cara kerja

Setiap bagian diberi komentar "APA" dan "MENGAPA". Penjelasan istilah ada di docs/BELAJAR.md.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import (
    aksesibel, analisis, cuplikan, dua_periode, ekspor_excel, glosarium, halaman_cetak, kamus_data, kesegaran,
    klasemen, konsentrasi, korelasi, laporan, muat_data, mulai_cepat, paket_data, panduan, pencarian,
    penyaring, sebaran, sitasi, tabel_silang, tautan, tren_periode,
)

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Global Conflict Tracker", page_icon="🌍", layout="wide")

TAHUN_MIN, TAHUN_MAX = 1989, 2026
WARNA_JENIS = {
    "Konflik negara": "#e0483e",
    "Konflik non-negara": "#f2a93b",
    "Kekerasan sepihak": "#7c9cf5",
}
URUTAN_JENIS = muat_data.URUTAN_JENIS
SKALA_PANAS = ["#2b1d1d", "#6b1f1f", "#b32d2d", "#e0483e", "#f58a5a", "#ffd27a"]
TEMPLATE = "plotly_dark"
DISCLAIMER = (
    "ℹ️ Sumber data: **UCDP Georeferenced Event Dataset 26.1** (Uppsala University), kejadian 1989–2025, ditambah "
    "**UCDP Candidate** untuk Januari–September 2026 (data awal, belum final). Angka korban adalah estimasi *best* "
    "UCDP, bukan hitungan resmi. Proyek ini bersifat edukatif dan tidak berafiliasi dengan lembaga mana pun."
)
PENJELASAN_JENIS = {
    "Konflik negara": "Pertempuran yang melibatkan pemerintah suatu negara (melawan negara lain atau kelompok pemberontak).",
    "Konflik non-negara": "Pertempuran antar kelompok bersenjata tanpa pemerintah di salah satu pihak, misalnya antar milisi atau kartel.",
    "Kekerasan sepihak": "Kekerasan oleh pemerintah atau kelompok bersenjata terhadap warga sipil yang tidak bersenjata.",
}


def rapikan(fig: go.Figure, tinggi: int = 420) -> go.Figure:
    """Gaya seragam untuk semua grafik Plotly: latar gelap, grid tipis, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE,
        height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=70, b=10),
        title=dict(y=0.97, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#2a2f3a", zeroline=False)
    return fig


def gaya_peta_dunia(fig: go.Figure) -> go.Figure:
    """Peta dunia gelap, dipotong di bawah 58°LS agar Antarktika tidak memakan tempat."""
    fig.update_geos(
        showframe=False, showcoastlines=False, showland=True, landcolor="#1b2029",
        showocean=True, oceancolor="#0e1117", showcountries=True, countrycolor="#2a2f3a",
        showlakes=False, bgcolor="rgba(0,0,0,0)",
        lataxis_range=[-58, 84], lonaxis_range=[-180, 180],
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=40, b=0),
        geo=dict(domain=dict(x=[0, 1], y=[0, 1])),
        legend=dict(orientation="h", y=0.02, x=0.01, yanchor="bottom", bgcolor="rgba(14,17,23,0.6)"),
    )
    return fig


def ribuan(angka: float) -> str:
    """Format 1234567 -> '1.234.567' (gaya Indonesia)."""
    return f"{int(round(angka)):,}".replace(",", ".")


def ringkas(angka: float) -> str:
    """Format singkat: 1.2 jt / 45 rb."""
    if angka >= 1_000_000:
        return f"{angka / 1_000_000:.1f} jt".replace(".", ",")
    if angka >= 10_000:
        return f"{angka / 1_000:.0f} rb"
    return ribuan(angka)


# ----------------------------------------------------------------------------
# 1. MUAT DATA (di-cache: CSV hanya dibaca sekali meskipun halaman dijalankan ulang)
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk korelasi…")
def muat_tabel_korelasi():
    """Berkas data yang punya pasangan kolom angka, dimuat sekali untuk 🔗 Korelasi dua kolom."""
    return korelasi.muat_berkas_korelasi()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data untuk dicetak…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data
def ambil_data():
    return muat_data.muat_negara_tahun(), muat_data.muat_grid(), muat_data.muat_konflik()


df_semua, grid_semua, konflik_semua = ambil_data()

# ----------------------------------------------------------------------------
# 2. SIDEBAR: filter
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.title("🌍 Global Conflict Tracker")
    st.caption("Konflik bersenjata di seluruh dunia, 1989–2026, dari data UCDP.")

    st.subheader("Filter")
    tahun_awal, tahun_akhir = st.slider(
        "Rentang tahun", TAHUN_MIN, TAHUN_MAX,
        tautan.baca_rentang(params_url, "tahun", TAHUN_MIN, TAHUN_MAX, (2000, TAHUN_MAX)),
    )
    jenis_pilihan = st.multiselect(
        "Jenis kekerasan",
        URUTAN_JENIS,
        default=tautan.baca_daftar(params_url, "jenis", URUTAN_JENIS, URUTAN_JENIS),
        help="Tiga kategori UCDP. Penjelasan ada di tab Cara Kerja.",
    )
    semua_wilayah = sorted(df_semua["wilayah"].unique())
    wilayah_pilihan = st.multiselect("Wilayah", semua_wilayah,
                                     default=tautan.baca_daftar(params_url, "wilayah", semua_wilayah, semua_wilayah))
    sertakan_awal = st.toggle(
        "Sertakan data awal 2026",
        value=True,
        help="Data UCDP Candidate (Jan–Sep 2026) belum final dan dapat direvisi.",
    )
    metrik = st.radio("Ukuran utama", ["korban", "kejadian"],
                      index=["korban", "kejadian"].index(tautan.baca_pilihan(params_url, "ukuran", ["korban", "kejadian"], "korban")),
                      format_func=lambda m: {"korban": "Korban jiwa", "kejadian": "Jumlah kejadian"}[m], horizontal=True)

    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"tahun": (tahun_awal, tahun_akhir), "jenis": jenis_pilihan, "wilayah": wilayah_pilihan, "ukuran": metrik}
    bawaan_url = {"tahun": (2000, TAHUN_MAX), "jenis": URUTAN_JENIS, "wilayah": semua_wilayah, "ukuran": "korban"}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    mode_belajar = st.toggle("🎓 Mode belajar", value=False, help="Tampilkan penjelasan dan potongan kode di setiap bagian.")
    st.caption("Data: UCDP GED 26.1 + UCDP Candidate. Lihat tab *Data & Sumber*.")

LABEL_METRIK = {"korban": "Korban jiwa", "kejadian": "Kejadian"}[metrik]

# ----------------------------------------------------------------------------
# 3. SARING DATA
# ----------------------------------------------------------------------------
# APA: terapkan filter ke tiga tabel. MENGAPA: df_semua tetap utuh agar pembanding tidak ikut berubah.
df = analisis.filter_data(df_semua, tahun_awal, tahun_akhir, jenis_pilihan, wilayah_pilihan, sertakan_awal)
grid = analisis.filter_data(grid_semua, tahun_awal, tahun_akhir, jenis_pilihan, None, sertakan_awal)
grid = grid[grid["negara"].isin(df["negara"].unique())]
konflik = analisis.filter_data(konflik_semua, tahun_awal, tahun_akhir, jenis_pilihan, None, sertakan_awal)
konflik = konflik[konflik["negara_utama"].isin(df["negara"].unique())]
ring = analisis.ringkasan(df)

# ----------------------------------------------------------------------------
# 4. HEADER + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.title("🌍 Global Conflict Tracker")
st.markdown(
    f"Peta dan tren **konflik bersenjata di seluruh dunia** berdasarkan data UCDP, "
    f"periode **{tahun_awal}–{tahun_akhir}**. Di mana perang terjadi, seberapa mematikan, dan bagaimana arahnya."
)

if df.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Longgarkan filter di sidebar.")
    st.stop()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Korban jiwa", ringkas(ring["korban"]), help="Estimasi best UCDP, dijumlahkan dalam rentang & filter aktif")
k2.metric("Kejadian tercatat", ringkas(ring["kejadian"]))
k3.metric("Negara terdampak", ring["negara"])
k4.metric("Negara paling mematikan", ring["negara_tertinggi"])
k4.caption(f"{ringkas(ring['korban_tertinggi'])} korban jiwa")
k5.metric("Tahun terburuk", ring["tahun_terburuk"])
k5.caption(f"{ringkas(ring['korban_tahun_terburuk'])} korban jiwa")
if sertakan_awal and tahun_akhir >= 2026:
    st.caption("⚠️ Angka 2026 hanya mencakup Januari–September dan berasal dari data awal UCDP Candidate.")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Korban per negara (UCDP)", df_semua["tahun"], "tahunan", jenis="tahun"),
    kesegaran.ringkas_dataset("Grid kejadian (UCDP)", grid_semua["tahun"], "tahunan", jenis="tahun"),
    kesegaran.ringkas_dataset("Konflik per tahun (UCDP)", konflik_semua["tahun"], "tahunan", jenis="tahun"),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["🗺️ Peta", "📈 Tren", "🔎 Negara", "📋 Data & Sumber", "🧭 Cara Kerja"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_tren, tab_negara, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ----------------------------------------------------------------------------
# 5. TAB PETA
# ----------------------------------------------------------------------------
with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    temuan = analisis.temuan_cepat(df, konflik)
    if temuan:
        st.markdown("**Temuan cepat:**\n" + "\n".join(f"- {k}" for k in temuan))
    c1, c2 = st.columns([1, 2])
    with c1:
        mode_peta = st.radio("Tampilan", ["Per negara", "Titik kejadian"], horizontal=True, help="Per negara = choropleth; titik = sel grid 0,5° (≈55 km)")
    with c2:
        tahun_peta = st.select_slider(
            "Tahun pada peta (geser untuk melihat satu tahun saja; filter sidebar tetap berlaku)",
            options=["Semua tahun"] + list(range(tahun_awal, tahun_akhir + 1)),
            value="Semua tahun",
        )

    df_peta = df if tahun_peta == "Semua tahun" else df[df["tahun"] == tahun_peta]
    grid_peta = grid if tahun_peta == "Semua tahun" else grid[grid["tahun"] == tahun_peta]
    judul_tahun = f"{tahun_awal}–{tahun_akhir}" if tahun_peta == "Semua tahun" else str(tahun_peta)

    if True:
        if mode_peta == "Per negara":
            negara_peta = analisis.peta_negara(df_peta, metrik)
            if negara_peta.empty:
                st.info("Tidak ada kejadian pada tahun ini.")
            else:
                # APA: warna memakai log10 agar Rwanda 1994 tidak membuat negara lain tampak kosong.
                negara_peta["log_nilai"] = np.log10(negara_peta[metrik])
                maks = float(negara_peta["log_nilai"].max())
                tick = [t for t in range(0, int(np.ceil(maks)) + 1)]
                fig = px.choropleth(
                    negara_peta,
                    locations="iso3",
                    color="log_nilai",
                    hover_name="negara",
                    hover_data={"iso3": False, "log_nilai": False, "korban": ":,", "kejadian": ":,", "intensitas": True, "wilayah": True},
                    color_continuous_scale=SKALA_PANAS,
                    range_color=(0, max(maks, 1)),
                    projection="natural earth",
                    title=f"{LABEL_METRIK} per negara, {judul_tahun}",
                )
                fig.update_coloraxes(
                    colorbar=dict(title=LABEL_METRIK, tickvals=tick, ticktext=[ribuan(10**t) for t in tick], len=0.5, thickness=10, x=0.93, y=0.45),
                )
                rapikan(fig, 520)
                gaya_peta_dunia(fig)
                aksesibel.tampilkan_grafik(st, "g1", fig, width="stretch")
        else:
            if grid_peta.empty:
                st.info("Tidak ada kejadian pada tahun ini.")
            else:
                sel = (
                    grid_peta.groupby(["lat", "lon", "jenis", "negara"], as_index=False)
                    .agg(korban=("korban", "sum"), kejadian=("kejadian", "sum"))
                )
                sel = sel[sel[metrik] > 0].sort_values(metrik, ascending=False)
                # APA: ukuran titik = akar dari nilai. MENGAPA: luas lingkaran proporsional dengan nilai, bukan diameternya.
                sel["ukuran"] = np.sqrt(sel[metrik])
                fig = px.scatter_geo(
                    sel,
                    lat="lat",
                    lon="lon",
                    size="ukuran",
                    color="jenis",
                    color_discrete_map=WARNA_JENIS,
                    category_orders={"jenis": URUTAN_JENIS},
                    hover_name="negara",
                    hover_data={"lat": False, "lon": False, "ukuran": False, "korban": ":,", "kejadian": ":,", "jenis": True},
                    size_max=30,
                    opacity=0.6,
                    projection="natural earth",
                    title=f"Titik kejadian ({LABEL_METRIK.lower()}), {judul_tahun}",
                )
                fig.update_traces(marker=dict(line=dict(width=0.4, color="#0e1117")))
                rapikan(fig, 520)
                gaya_peta_dunia(fig)
                aksesibel.tampilkan_grafik(st, "g2", fig, width="stretch")
        st.caption(DISCLAIMER)

    # Peringkat negara untuk tahun yang sama
    top = analisis.top_negara(df_peta, 12, metrik)
    if not top.empty:
        fig = px.bar(
            top.sort_values(metrik),
            x=metrik,
            y="negara",
            orientation="h",
            color="wilayah",
            text=top.sort_values(metrik)[metrik].map(ribuan),
            title=f"12 negara dengan {LABEL_METRIK.lower()} terbanyak, {judul_tahun}",
            labels={metrik: LABEL_METRIK, "negara": "", "wilayah": "Wilayah"},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_yaxes(categoryorder="total ascending")
        aksesibel.tampilkan_grafik(st, "g3", rapikan(fig, 440), width="stretch")

    if mode_belajar:
        with st.expander("🎓 Di balik peta ini"):
            st.markdown(
                """
**Choropleth** mewarnai negara berdasarkan satu angka. Plotly mengenali negara lewat kode **ISO-3** (`IDN`, `UKR`),
sedangkan UCDP memakai nama seperti `DR Congo (Zaire)`. Pemetaan nama → ISO-3 ada di `src/negara.py`.

**Mengapa skala log?** Rwanda 1994 mencatat ~800 ribu korban, sementara banyak negara hanya puluhan. Pada skala
linear, semua negara lain akan tampak "kosong". Dengan `log10`, 10 → 1, 1.000 → 3, 100.000 → 5, sehingga
perbedaan antar negara kecil tetap terlihat.

**Titik kejadian** bukan koordinat persis setiap kejadian (ada 434 ribu baris di data mentah), melainkan
agregasi per **sel grid 0,5°** (sekitar 55 km). Lihat `src/siapkan_data.py` fungsi `agregasi_grid`.
                """
            )
            st.code(
                'negara_peta["log_nilai"] = np.log10(negara_peta["korban"])\n'
                'px.choropleth(negara_peta, locations="iso3", color="log_nilai", projection="natural earth")',
                language="python",
            )

# ----------------------------------------------------------------------------
# 6. TAB TREN
# ----------------------------------------------------------------------------
with tab_tren:
    tampilkan_tip(LABEL_TAB[1])
    per_jenis = analisis.per_tahun(df, "jenis")
    fig = px.area(
        per_jenis,
        x="tahun",
        y=metrik,
        color="jenis",
        color_discrete_map=WARNA_JENIS,
        category_orders={"jenis": URUTAN_JENIS},
        title=f"{LABEL_METRIK} per tahun menurut jenis kekerasan",
        labels={"tahun": "", metrik: LABEL_METRIK, "jenis": ""},
    )
    fig.update_traces(line=dict(width=0.5))
    aksesibel.tampilkan_grafik(st, "g4", rapikan(fig, 420), width="stretch")

    kolom_a, kolom_b = st.columns(2)
    with kolom_a:
        per_wilayah = analisis.per_tahun(df, "wilayah")
        fig = px.bar(
            per_wilayah,
            x="tahun",
            y=metrik,
            color="wilayah",
            title=f"{LABEL_METRIK} per tahun menurut wilayah",
            labels={"tahun": "", metrik: LABEL_METRIK, "wilayah": ""},
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        aksesibel.tampilkan_grafik(st, "g5", rapikan(fig, 400), width="stretch")
    with kolom_b:
        n_top = st.slider("Jumlah negara pada grafik garis", 3, 12, 6)
        daftar_top = analisis.top_negara(df, n_top, metrik)["negara"].tolist()
        garis = analisis.per_tahun(df[df["negara"].isin(daftar_top)], "negara")
        fig = px.line(
            garis,
            x="tahun",
            y=metrik,
            color="negara",
            markers=True,
            title=f"{n_top} negara dengan {LABEL_METRIK.lower()} terbanyak, per tahun",
            labels={"tahun": "", metrik: LABEL_METRIK, "negara": ""},
            category_orders={"negara": daftar_top},
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_traces(line=dict(width=2), marker=dict(size=5))
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig, 400), width="stretch")

    kolom_c, kolom_d = st.columns(2)
    with kolom_c:
        if metrik == "korban":
            rentang = analisis.per_tahun(df)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=rentang["tahun"], y=rentang["korban_max"], line=dict(width=0), showlegend=False, hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=rentang["tahun"], y=rentang["korban_min"], fill="tonexty", fillcolor="rgba(224,72,62,0.18)", line=dict(width=0), name="Rentang low–high"))
            fig.add_trace(go.Scatter(x=rentang["tahun"], y=rentang["korban"], line=dict(color="#e0483e", width=2.5), name="Estimasi best"))
            fig.update_layout(title="Ketidakpastian estimasi: best vs low–high", yaxis_title="Korban jiwa")
            aksesibel.tampilkan_grafik(st, "g7", rapikan(fig, 380), width="stretch")
        else:
            # Hanya buang baris tanpa selisih (tahun pertama); persen boleh kosong saat tahun lalu 0.
            perubahan = analisis.perubahan_tahunan(df).dropna(subset=["selisih"])
            fig = px.bar(
                perubahan,
                x="tahun",
                y="selisih",
                color=perubahan["selisih"] > 0,
                color_discrete_map={True: "#e0483e", False: "#5cb27c"},
                title="Perubahan korban jiwa dari tahun sebelumnya",
                labels={"tahun": "", "selisih": "Selisih korban"},
            )
            fig.update_layout(showlegend=False)
            aksesibel.tampilkan_grafik(st, "g8", rapikan(fig, 380), width="stretch")
    with kolom_d:
        sipil = analisis.pangsa_sipil(df)
        fig = px.line(
            sipil,
            x="tahun",
            y="pangsa_sipil_pct",
            markers=True,
            title="Persentase korban sipil dari seluruh korban",
            labels={"tahun": "", "pangsa_sipil_pct": "% sipil"},
        )
        fig.update_traces(line=dict(color="#7c9cf5", width=2.5))
        fig.update_yaxes(range=[0, 100], ticksuffix="%")
        aksesibel.tampilkan_grafik(st, "g9", rapikan(fig, 380), width="stretch")

    intensitas = analisis.konflik_per_intensitas(konflik)
    if not intensitas.empty:
        fig = px.bar(
            intensitas.melt("tahun", var_name="Intensitas", value_name="Konflik"),
            x="tahun", y="Konflik", color="Intensitas",
            color_discrete_map={"Konflik minor": "#f2a65a", "Perang": "#d7263d"},
            category_orders={"Intensitas": analisis.URUTAN_INTENSITAS},
            title="Jumlah konflik aktif per tahun: konflik minor (25–999 korban) vs perang (≥ 1.000)",
            labels={"tahun": "", "Intensitas": ""},
        )
        aksesibel.tampilkan_grafik(st, "g10", rapikan(fig, 360), width="stretch")
        st.caption("Dihitung per konflik per tahun, seperti definisi UCDP. Satu negara bisa punya beberapa konflik sekaligus.")

    st.subheader("Konflik paling mematikan dalam rentang ini")
    teratas = analisis.konflik_teratas(konflik, 10)
    teratas_tampil = teratas.assign(
        periode=teratas["tahun_awal"].astype(str) + "–" + teratas["tahun_akhir"].astype(str),
        korban=teratas["korban"].map(ribuan),
        kejadian=teratas["kejadian"].map(ribuan),
    )[["konflik", "jenis", "periode", "korban", "kejadian"]]
    teratas_tampil.columns = ["Konflik (nama UCDP)", "Jenis", "Periode aktif", "Korban jiwa", "Kejadian"]
    st.dataframe(teratas_tampil, width="stretch", hide_index=True)
    st.caption("Nama konflik mengikuti UCDP: `Negara: Government` berarti perang melawan pemerintah; `A - B` berarti pertempuran dua pihak; `X - Civilians` berarti kekerasan sepihak.")

    if mode_belajar:
        with st.expander("🎓 Membaca grafik tren"):
            st.markdown(
                """
- **Best, low, high.** Untuk setiap kejadian UCDP mencatat tiga angka: estimasi paling masuk akal (*best*),
  batas bawah (*low*) dan batas atas (*high*) dari berbagai sumber berita. Pita merah muda menunjukkan seberapa
  tidak pasti jumlah total per tahun. Pada tahun perang besar (Suriah 2014, Ukraina 2022) rentangnya sangat lebar.
- **Pangsa sipil** = `korban_sipil / korban`. Kolom `deaths_civilians` di UCDP hanya diisi jika sumber menyebut
  korban sipil secara eksplisit, sehingga angka ini cenderung **terlalu rendah**.
- **Grafik area bertumpuk** cocok untuk melihat total sekaligus komposisi, tetapi kurang tepat untuk membandingkan
  lapisan tengah. Untuk perbandingan antar negara dipakai grafik garis.
                """
            )
            st.code(
                "per_jenis = df.groupby(['tahun', 'jenis'], as_index=False)['korban'].sum()\n"
                "px.area(per_jenis, x='tahun', y='korban', color='jenis')",
                language="python",
            )

# ----------------------------------------------------------------------------
# 7. TAB NEGARA
# ----------------------------------------------------------------------------
with tab_negara:
    tampilkan_tip(LABEL_TAB[2])
    urutan_negara = analisis.top_negara(df, 500, metrik)["negara"].tolist()
    negara_terpilih = st.selectbox("Pilih negara (diurutkan dari yang paling terdampak dalam rentang aktif)", urutan_negara, index=0)
    profil = analisis.profil_negara(df, konflik, negara_terpilih)
    info = df[df["negara"] == negara_terpilih].iloc[0]

    n1, n2, n3, n4, n5 = st.columns(5)
    n1.metric("Korban jiwa", ringkas(profil["korban"]), help=f"{tahun_awal}–{tahun_akhir}")
    n2.metric("Kejadian", ringkas(profil["kejadian"]))
    n3.metric("Korban sipil tercatat", ringkas(profil["korban_sipil"]))
    n4.metric("Tahun puncak", profil["tahun_puncak"])
    n4.caption(f"{ringkas(profil['korban_puncak'])} korban jiwa")
    n5.metric("Tahun ≥ 25 korban", profil["tahun_aktif"], help="Jumlah tahun di mana negara ini melewati ambang konflik aktif UCDP (25 korban)")
    tren5 = analisis.tren_lima_tahun(profil["total"], metrik)
    if tren5["tahun_akhir"] is not None:
        arah = "-" if tren5["perubahan_pct"] is None else f"{tren5['perubahan_pct']:+.0f}% vs 5 tahun sebelumnya"
        st.metric(
            f"Rata-rata {LABEL_METRIK.lower()} per tahun, 5 tahun terakhir (s.d. {tren5['tahun_akhir']})",
            ringkas(tren5["rata_baru"]), arah, delta_color="inverse" if tren5["perubahan_pct"] is not None else "off",
            help="Tahun tanpa catatan dihitung 0. Naik = merah, turun = hijau.",
        )

    kolom_e, kolom_f = st.columns([3, 2])
    with kolom_e:
        fig = px.bar(
            profil["tren"],
            x="tahun",
            y=metrik,
            color="jenis",
            color_discrete_map=WARNA_JENIS,
            category_orders={"jenis": URUTAN_JENIS},
            title=f"{negara_terpilih}: {LABEL_METRIK.lower()} per tahun",
            labels={"tahun": "", metrik: LABEL_METRIK, "jenis": ""},
        )
        fig.add_hline(y=analisis.AMBANG_PERANG, line_dash="dot", line_color="#aaaaaa", annotation_text="ambang perang (1.000)", annotation_position="top left")
        aksesibel.tampilkan_grafik(st, "g11", rapikan(fig, 420), width="stretch")
    with kolom_f:
        grid_negara = grid[grid["negara"] == negara_terpilih]
        sel = grid_negara.groupby(["lat", "lon"], as_index=False).agg(korban=("korban", "sum"), kejadian=("kejadian", "sum"))
        sel = sel[sel[metrik] > 0]
        if sel.empty:
            st.info("Tidak ada titik untuk ditampilkan.")
        else:
            sel["ukuran"] = np.sqrt(sel[metrik])
            fig = px.scatter_geo(
                sel, lat="lat", lon="lon", size="ukuran", color=metrik,
                color_continuous_scale=SKALA_PANAS, size_max=22, opacity=0.8,
                hover_data={"lat": False, "lon": False, "ukuran": False, "korban": ":,", "kejadian": ":,"},
                title=f"Sebaran kejadian di {negara_terpilih}",
            )
            fig.update_geos(
                fitbounds="locations", showframe=False, showcoastlines=False, showland=True, landcolor="#1b2029",
                showocean=True, oceancolor="#0e1117", showcountries=True, countrycolor="#3a404d", bgcolor="rgba(0,0,0,0)",
            )
            fig.update_coloraxes(showscale=False)
            rapikan(fig, 420)
            fig.update_layout(margin=dict(l=0, r=0, t=50, b=0))
            aksesibel.tampilkan_grafik(st, "g12", fig, width="stretch")

    st.subheader(f"Konflik utama di {negara_terpilih}")
    if profil["konflik"].empty:
        st.info("Tidak ada konflik yang berpusat di negara ini dalam rentang aktif.")
    else:
        kt = profil["konflik"].assign(
            periode=profil["konflik"]["tahun_awal"].astype(str) + "–" + profil["konflik"]["tahun_akhir"].astype(str),
            korban=profil["konflik"]["korban"].map(ribuan),
            kejadian=profil["konflik"]["kejadian"].map(ribuan),
        )[["konflik", "jenis", "periode", "korban", "kejadian"]]
        kt.columns = ["Konflik (nama UCDP)", "Jenis", "Periode aktif", "Korban jiwa", "Kejadian"]
        st.dataframe(kt, width="stretch", hide_index=True)
    st.caption(f"Wilayah UCDP: {info['wilayah']} · kode ISO-3: {info['iso3']}. Konflik dikaitkan ke negara tempat kejadian terbanyak terjadi.")

    st.subheader(f"Bandingkan {negara_terpilih} dengan negara lain")
    pembanding_opsi = [n for n in urutan_negara if n != negara_terpilih]
    if pembanding_opsi:
        pembanding = st.selectbox("Negara pembanding", pembanding_opsi, index=0, key="negara_pembanding")
        banding = analisis.bandingkan_negara(df, negara_terpilih, pembanding, metrik)
        fig = px.line(
            banding.reset_index().melt("tahun", var_name="Negara", value_name=metrik),
            x="tahun", y=metrik, color="Negara", markers=True,
            title=f"{LABEL_METRIK} per tahun: {negara_terpilih} vs {pembanding}",
            labels={"tahun": "", metrik: LABEL_METRIK, "Negara": ""},
        )
        aksesibel.tampilkan_grafik(st, "g13", rapikan(fig, 360), width="stretch")
        total = banding.sum()
        st.caption(
            f"Total {tahun_awal}–{tahun_akhir}: {negara_terpilih} {ribuan(total[negara_terpilih])}, "
            f"{pembanding} {ribuan(total[pembanding])}. Tahun tanpa catatan dihitung 0."
        )

    if mode_belajar:
        with st.expander("🎓 Bagaimana satu negara dirangkum"):
            st.markdown(
                """
Semua angka pada tab ini berasal dari satu fungsi, `profil_negara()` di `src/analisis.py`, yang menyaring tabel
negara-tahun ke satu negara lalu menjumlahkannya per tahun dan per jenis. Ambang **25 korban** dan **1.000 korban**
adalah definisi UCDP untuk *konflik aktif* dan *perang*; di sini diterapkan pada total per negara, jadi sifatnya
indikatif (satu negara dapat memuat beberapa konflik sekaligus).
                """
            )
            st.code(
                "d = negara_tahun[negara_tahun['negara'] == negara]\n"
                "tren = d.groupby(['tahun', 'jenis'], as_index=False)['korban'].sum()\n"
                "tahun_aktif = (d.groupby('tahun')['korban'].sum() >= 25).sum()",
                language="python",
            )

# ----------------------------------------------------------------------------
# 8. TAB DATA & SUMBER
# ----------------------------------------------------------------------------
with tab_data:
    tampilkan_tip(LABEL_TAB[3])
    st.markdown(
        """
Tiga tabel di bawah adalah hasil agregasi dari data mentah UCDP (434 ribu kejadian, ~270 MB) oleh
`src/siapkan_data.py`. Filter sidebar berlaku untuk tabel yang ditampilkan dan file yang diunduh.
        """
    )
    pilihan_tabel = st.radio(
        "Tabel",
        ["Negara × tahun", "Konflik × tahun", "Grid peta"],
        horizontal=True,
    )
    tabel = {"Negara × tahun": df, "Konflik × tahun": konflik, "Grid peta": grid}[pilihan_tabel]
    teks_cari = st.text_input("🔎 Cari di tabel", placeholder="mis. ukraina, sudan non-negara, myanmar sepihak",
                              help="Semua kata harus muncul di kolom teks (negara, konflik, jenis, wilayah, status).")
    tabel = analisis.saring_teks(tabel, teks_cari)
    nama_unduh = {"Negara × tahun": "korban_negara_tahun", "Konflik × tahun": "konflik_tahun", "Grid peta": "grid_kejadian"}[pilihan_tabel]
    st.caption(f"{ribuan(len(tabel))} baris. Kolom `status` = `final` (GED 26.1) atau `awal` (UCDP Candidate 2026).")
    st.dataframe(tabel.head(2000), width="stretch", hide_index=True, height=380)
    st.download_button(
        "⬇️ Download CSV (sesuai filter)",
        tabel.to_csv(index=False).encode("utf-8"),
        file_name=f"{nama_unduh}_{tahun_awal}_{tahun_akhir}.csv",
        mime="text/csv",
    )
    st.download_button(
        "📝 Unduh laporan Markdown", laporan.laporan_markdown(df, tahun_awal, tahun_akhir, konflik).encode("utf-8"),
        file_name=f"laporan_konflik_{tahun_awal}_{tahun_akhir}.md", mime="text/markdown",
        help="Angka utama, negara dan konflik dengan korban terbanyak, serta korban per jenis sesuai filter dalam format Markdown.",
    )
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum filter saat ini. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(df, tahun_awal, tahun_akhir), language=None)
    with st.expander("🩺 Cek kualitas data (negara × tahun sesuai filter)"):
        st.caption("Pemeriksaan otomatis: baris ganda, negara kosong, jenis atau status tidak dikenal, korban negatif atau di luar "
                   "rentang min–max, korban sipil melebihi total. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(df), width="stretch", hide_index=True)

    st.subheader("Sumber")
    st.markdown(
        """
| Sumber | Isi | Lisensi / akses |
|---|---|---|
| [UCDP Georeferenced Event Dataset (GED) 26.1](https://ucdp.uu.se/downloads/index.html#ged_global) | Kejadian kekerasan mematikan 1989–2025 dengan koordinat, tanggal, pihak, estimasi korban | Gratis, tanpa registrasi, CC BY 4.0 |
| [UCDP Candidate Events Dataset](https://ucdp.uu.se/downloads/index.html#candidate) | Kejadian 2026 (Jan–Sep) yang belum melewati tinjauan akhir | Gratis, tanpa registrasi |
| [Codebook UCDP GED](https://ucdp.uu.se/downloads/ged/ged261.pdf) | Definisi kolom, ambang 25 korban, tiga jenis kekerasan | - |

Kutipan yang diminta UCDP: Davies, Pettersson, Sollenberg & Öberg (2026), *Journal of Peace Research*;
Sundberg & Melander (2013), *Journal of Peace Research* 50(4).
        """
    )
    st.subheader("Keterbatasan yang perlu diingat")
    st.markdown(
        """
1. **UCDP hanya mencatat kematian langsung akibat kekerasan** yang dapat diverifikasi dari sumber berita atau laporan.
   Kematian tidak langsung (kelaparan, penyakit, runtuhnya layanan kesehatan) tidak termasuk, padahal sering kali jauh lebih besar.
2. **Hanya kejadian dengan minimal 1 korban jiwa** yang masuk, dan hanya untuk konflik/pihak yang pernah melewati
   ambang 25 korban dalam setahun. Kekerasan kriminal biasa tidak masuk kecuali pelakunya kelompok terorganisasi (misalnya kartel Meksiko).
3. **Liputan media tidak merata.** Konflik yang sulit diliput (Tigray, Myanmar, Sudan) hampir pasti kurang tercatat; rentang low–high memberi gambaran ketidakpastiannya.
4. **Negara mengikuti lokasi kejadian**, bukan kewarganegaraan korban. Serangan di perbatasan dapat tercatat di negara tetangga.
5. **Data 2026 bersifat awal** (UCDP Candidate): dikodekan lebih cepat dengan tinjauan lebih sedikit, dan hanya sampai September.
6. **Nama negara UCDP mengikuti entitas saat ini** (misalnya kejadian 1989 di Uni Soviet tercatat di bawah negara penerusnya).
        """
    )
    st.caption(DISCLAIMER)

# ----------------------------------------------------------------------------
# 9. TAB CARA KERJA
# ----------------------------------------------------------------------------
with tab_cara:
    tampilkan_tip(LABEL_TAB[4])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: korelasi dua kolom angka. MENGAPA: "apakah X naik kalau Y naik?" sering dijawab dengan perasaan; dua ukuran yang
    # berdampingan plus diagram pencarnya menunjukkan kapan jawabannya kuat dan kapan hanya ditarik satu nilai ekstrem.
    with st.expander(korelasi.JUDUL):
        st.caption(korelasi.PENGANTAR)
        kr_tabel = muat_tabel_korelasi()
        if not kr_tabel:
            st.info(korelasi.TANPA_DATA)
        else:
            kr_nama = list(kr_tabel)
            kr_berkas = st.selectbox(
                "Berkas data", kr_nama, key="korelasi_berkas",
                index=kr_nama.index(korelasi.BERKAS_CONTOH) if korelasi.BERKAS_CONTOH in kr_nama else 0,
            )
            kr_df = kr_tabel[kr_berkas]
            kr_pasangan = korelasi.semua_pasangan(kr_df, korelasi.kolom_angka(kr_df))
            kr_opsi = [k.label for k in kr_pasangan]
            kr_contoh = " × ".join(korelasi.CONTOH)
            kr_pilihan = st.selectbox("Pasangan kolom (paling erat di atas)", kr_opsi, key="korelasi_pasangan",
                                      index=kr_opsi.index(kr_contoh) if kr_contoh in kr_opsi else 0)
            kr_hasil = kr_pasangan[kr_opsi.index(kr_pilihan)]
            st.caption(korelasi.teks_ringkasan(kr_hasil))
            aksesibel.tampilkan_grafik(st, "korelasi", korelasi.grafik(kr_df, kr_hasil, template=TEMPLATE),
                                       deskripsi=korelasi.deskripsi(kr_df, kr_hasil), width="stretch",
                                       key="grafik_korelasi")
            st.dataframe(pd.DataFrame(korelasi.tabel_pasangan(kr_pasangan)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua pasangan (.csv)", korelasi.csv_pasangan(kr_pasangan),
                               "korelasi_pasangan.csv", "text/csv", key="unduh_korelasi")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = ks_tabel[ks_berkas]
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh klasemen (.csv)", klasemen.csv_klasemen(kl_hasil),
                                   klasemen.nama_berkas_csv(kl_berkas, kl_hasil), "text/csv", key="unduh_klasemen")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
                st.download_button(
                    "⬇️ Unduh perbandingan (.csv)", dua_periode.csv_banding(bp_baris, bp_a.label, bp_b.label),
                    dua_periode.nama_berkas_csv(bp_berkas, bp_a, bp_b), "text/csv", key="unduh_periode",
                )
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
                st.download_button("⬇️ Unduh hasil pencarian (.csv)", pencarian.hasil_csv(hasil_cari),
                                   pencarian.nama_berkas_hasil(kata_cari), "text/csv", key="unduh_hasil_cari")
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh laporan perubahan (.md)",
                               cuplikan.laporan_markdown(daftar_perubahan, cuplikan_lama.get("dibuat"), sitasi.PROYEK.judul),
                               cuplikan.nama_berkas_laporan(), "text/markdown", key="unduh_perubahan")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: UCDP", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")
        st.download_button("⬇️ Unduh glosarium (.md)", glosarium.glosarium_markdown(), "glosarium.md", "text/markdown",
                           key="unduh_glosarium")

    st.markdown(
        """
### Alur data

```
ucdp.uu.se (zip 39 MB)  ──►  src/siapkan_data.py  ──►  data/*.csv (3 tabel, ~4 MB)  ──►  src/muat_data.py
                              agregasi per negara-tahun,                                      │
                              grid 0,5°, per konflik                                           ▼
                                                                    sidebar (filter) ──► src/analisis.py ──► app.py (peta & grafik)
```

Data mentah tidak disimpan di repositori karena ukurannya. Untuk memperbarui ke rilis UCDP berikutnya, cukup ganti
URL di `src/siapkan_data.py` lalu jalankan `python -m src.siapkan_data`.

### Tiga jenis kekerasan menurut UCDP
        """
    )
    for nama, teks in PENJELASAN_JENIS.items():
        st.markdown(f"- <span style='color:{WARNA_JENIS[nama]}'>●</span> **{nama}** — {teks}", unsafe_allow_html=True)
    st.markdown(
        """
### Istilah penting

| Istilah | Arti |
|---|---|
| **Kejadian (event)** | Satu peristiwa kekerasan mematikan pada satu lokasi dan tanggal tertentu, dengan pihak yang teridentifikasi |
| **Best / low / high** | Tiga estimasi korban per kejadian; *best* adalah angka yang paling dapat dipertanggungjawabkan |
| **Konflik aktif** | Konflik dengan ≥ 25 korban jiwa dalam satu tahun kalender |
| **Perang** | Konflik dengan ≥ 1.000 korban jiwa dalam satu tahun kalender |
| **Korban sipil** | Kolom `deaths_civilians`; hanya terisi jika sumber menyebutnya secara eksplisit |
| **Sel grid 0,5°** | Kotak 0,5 × 0,5 derajat (≈ 55 km di khatulistiwa) tempat kejadian dijumlahkan untuk peta titik |

### Fungsi inti (`src/analisis.py`)

| Fungsi | Yang dihitung |
|---|---|
| `filter_data(df, awal, akhir, jenis, wilayah, sertakan_awal)` | Menyaring tabel sesuai sidebar |
| `ringkasan(df)` | Angka KPI: total korban, kejadian, negara, negara dan tahun terburuk |
| `per_tahun(df, kolom)` | Jumlah per tahun, opsional dipecah per jenis / wilayah / negara |
| `top_negara(df, n, metrik)` | Peringkat negara |
| `perubahan_tahunan(df)` | Selisih dan persen perubahan antar tahun |
| `pangsa_sipil(df)` | Persentase korban sipil |
| `kategori_intensitas(korban)` | Label "Di bawah ambang / Konflik minor / Perang" |
| `profil_negara(...)` | Semua tabel untuk tab Negara |

Seluruh fungsi tersebut murni pandas dan diuji dengan `pytest` (`tests/test_analisis.py`).
        """
    )
    if mode_belajar:
        with st.expander("🎓 Mengapa data diagregasi dulu, bukan dibaca langsung?"):
            st.markdown(
                """
Membaca 270 MB CSV setiap kali aplikasi dibuka akan lambat dan melewati batas memori Streamlit Community Cloud.
Karena dashboard hanya membutuhkan jumlah per negara-tahun, per sel grid, dan per konflik, agregasi dilakukan
**sekali** di `siapkan_data.py` dan hasilnya (sekitar 4 MB) yang disimpan. Pola ini disebut *pre-aggregation*
dan sangat umum pada dashboard: pisahkan pekerjaan berat (ETL) dari tampilan.
                """
            )
            st.code(
                "g = kejadian.groupby(['negara', 'iso3', 'wilayah', 'tahun', 'jenis'], as_index=False).agg(\n"
                "    kejadian=('korban', 'size'), korban=('korban', 'sum'), korban_sipil=('korban_sipil', 'sum'))",
                language="python",
            )
