"""Glosarium istilah konflik bersenjata.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'UCDP': (
        'Uppsala Conflict Data Program, basis data konflik bersenjata dari Universitas Uppsala.'
    ),
    'UCDP GED': (
        'Georeferenced Event Dataset: setiap kejadian kekerasan lengkap dengan lokasi, tanggal, dan perkiraan korban.'
    ),
    'Kekerasan berbasis negara': (
        'Konflik bersenjata yang melibatkan setidaknya satu pemerintah.'
    ),
    'Kekerasan non-negara': (
        'Pertempuran antara kelompok bersenjata tanpa melibatkan pemerintah.'
    ),
    'Kekerasan satu pihak': (
        'Serangan sengaja terhadap warga sipil oleh pemerintah atau kelompok terorganisasi.'
    ),
    'Korban jiwa (best)': (
        'Perkiraan terbaik UCDP untuk jumlah kematian dalam satu kejadian.'
    ),
    'Perkiraan rendah dan tinggi': (
        'Batas bawah dan atas jumlah korban ketika sumber saling berbeda.'
    ),
    'Kejadian': (
        'Satu insiden kekerasan yang tercatat pada satu tempat dan waktu.'
    ),
    'Choropleth': (
        'Peta yang mewarnai setiap negara menurut nilainya.'
    ),
    'Sel grid': (
        'Kotak 0,5 derajat (sekitar 55 km) untuk mengelompokkan titik kejadian di peta.'
    ),
    'Wilayah': (
        'Pengelompokan negara menurut kawasan, misalnya Afrika atau Asia.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti


def glosarium_markdown(glosarium: Mapping[str, str] | None = None, judul: str = "Glosarium istilah") -> str:
    """Seluruh glosarium sebagai Markdown (urut abjad), siap diunduh atau ditempel ke catatan."""
    baris = [f"# {judul}", ""]
    for istilah, arti in cari_istilah("", glosarium):
        baris.append(f"- **{istilah}**: {arti}")
    return "\n".join(baris) + "\n"
