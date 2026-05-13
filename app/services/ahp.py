"""
Modul perhitungan AHP (Analytic Hierarchy Process)
Matriks perbandingan berpasangan adalah HARDCODED sesuai spesifikasi dokumen.
Bobot final: Pasar=28%, Modal=22%, Operasional=18%, Kompetitor=16%, Regulasi=10%, Tren=6%
"""
import math

# ============================================================
# HARDCODED: Matriks Perbandingan Berpasangan (Saaty Scale)
# Urutan: [Pasar, Modal, Ops, Kompetitor, Regulasi, Tren]
# ============================================================
MATRIKS_AHP = [
    [1,    2,    2,    2,    4,    5],    # Pasar
    [1/2,  1,    1,    2,    3,    4],    # Modal
    [1/2,  1,    1,    2,    3,    4],    # Operasional
    [1/2,  1/2,  1/2,  1,    2,    3],   # Kompetitor
    [1/4,  1/3,  1/3,  1/2,  1,    2],   # Regulasi
    [1/5,  1/4,  1/4,  1/3,  1/2,  1],   # Tren
]

# Random Index untuk uji konsistensi (RI) berdasarkan jumlah kriteria
RANDOM_INDEX = {1: 0, 2: 0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32}

# Nama dimensi
DIMENSI_NAMA = ['Potensi Pasar', 'Kelayakan Modal', 'Kesiapan Operasional',
                'Analisis Kompetitor', 'Kelayakan Regulasi', 'Tren & Peluang']

DIMENSI_KEY = ['pasar', 'modal', 'operasional', 'kompetitor', 'regulasi', 'tren']

def hitung_bobot_ahp():
    """Hitung bobot AHP dari matriks perbandingan berpasangan."""
    n = len(MATRIKS_AHP)

    # Langkah 1: Jumlah kolom
    jumlah_kolom = [sum(MATRIKS_AHP[i][j] for i in range(n)) for j in range(n)]

    # Langkah 2: Normalisasi matriks
    matriks_normal = []
    for i in range(n):
        baris = [MATRIKS_AHP[i][j] / jumlah_kolom[j] for j in range(n)]
        matriks_normal.append(baris)

    # Langkah 3: Eigenvector (rata-rata baris)
    bobot = [sum(baris) / n for baris in matriks_normal]

    # Langkah 4: Uji Konsistensi
    lambda_max = sum(
        sum(MATRIKS_AHP[i][j] * bobot[j] for j in range(n)) / bobot[i]
        for i in range(n)
    ) / n

    ci = (lambda_max - n) / (n - 1)
    cr = ci / RANDOM_INDEX[n]

    return {
        'bobot': bobot,
        'lambda_max': lambda_max,
        'ci': ci,
        'cr': cr,
        'konsisten': cr < 0.10
    }

# Hitung sekali saat modul diload
_ahp_result = hitung_bobot_ahp()
BOBOT_AHP = _ahp_result['bobot']

def hitung_skor_dimensi(dimensi_data):
    """
    Hitung skor per dimensi dari rata-rata nilai skala input user.
    dimensi_data: list of dict, masing-masing punya key 'skor' (list of int 1-5)
    Returns: dict {key: skor_rata_rata}
    """
    skor_per_dimensi = {}
    for i, dim in enumerate(dimensi_data):
        skor_list = [s for s in dim.get('skor', []) if s is not None]
        if skor_list:
            skor_per_dimensi[DIMENSI_KEY[i]] = sum(skor_list) / len(skor_list)
        else:
            skor_per_dimensi[DIMENSI_KEY[i]] = 3.0  # default netral
    return skor_per_dimensi

def hitung_skor_agregat(skor_per_dimensi):
    """Hitung skor agregat AHP (weighted sum)."""
    total = 0
    for i, key in enumerate(DIMENSI_KEY):
        total += skor_per_dimensi.get(key, 0) * BOBOT_AHP[i]
    return round(total, 3)

def get_bobot_dict():
    """Return bobot sebagai dict dengan key nama dimensi."""
    return {DIMENSI_KEY[i]: round(BOBOT_AHP[i], 4) for i in range(len(DIMENSI_KEY))}

def get_info():
    """Return info lengkap AHP untuk debugging."""
    return {
        'bobot': get_bobot_dict(),
        'cr': round(_ahp_result['cr'], 4),
        'ci': round(_ahp_result['ci'], 4),
        'lambda_max': round(_ahp_result['lambda_max'], 4),
        'konsisten': _ahp_result['konsisten']
    }
