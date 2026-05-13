"""
Modul perhitungan TOPSIS (Technique for Order Preference by Similarity to Ideal Solution)
Nilai ideal per strategi adalah HARDCODED sesuai spesifikasi dokumen.
"""
import math
from app.services.ahp import BOBOT_AHP, DIMENSI_KEY

# ============================================================
# HARDCODED: Matriks Nilai Ideal per Strategi
# Urutan kolom: [Pasar, Modal, Ops, Kompetitor, Regulasi, Tren]
# Skala 1-5
# ============================================================
STRATEGI = [
    {'kode': 'S1', 'nama': 'Penetrasi Pasar',       'nilai_ideal': [5, 4, 5, 3, 3, 3]},
    {'kode': 'S2', 'nama': 'Diferensiasi',           'nilai_ideal': [4, 3, 4, 4, 3, 4]},
    {'kode': 'S3', 'nama': 'Fokus Niche',            'nilai_ideal': [3, 2, 3, 5, 3, 3]},
    {'kode': 'S4', 'nama': 'Bootstrap / Organik',   'nilai_ideal': [2, 1, 2, 3, 2, 2]},
]

def jalankan_topsis(skor_final_dimensi):
    """
    Jalankan TOPSIS untuk meranking 4 strategi berdasarkan skor final dimensi user.
    
    skor_final_dimensi: dict {key: nilai_float} — skor setelah dikali adjustment_factor NLP
    Returns: list of dict dengan ranking strategi
    """
    n_alternatif = len(STRATEGI)
    n_kriteria = len(DIMENSI_KEY)

    # Susun skor user sebagai vektor (1 baris, 6 kolom)
    skor_user = [skor_final_dimensi.get(k, 3.0) for k in DIMENSI_KEY]

    # Gabungkan: matriks keputusan = [4 strategi + 1 user] x 6 dimensi
    # Untuk TOPSIS klasik, kita bandingkan 4 strategi terhadap skor user
    # Dengan memasukkan skor user sebagai patokan (closest to user profile = best)
    
    # Matriks keputusan: 4 baris (strategi) x 6 kolom (dimensi)
    matriks = [s['nilai_ideal'] for s in STRATEGI]

    # Langkah 1 — Normalisasi Vektor
    # Hitung akar jumlah kuadrat per kolom
    akar_kuadrat = []
    for j in range(n_kriteria):
        kolom = [matriks[i][j] for i in range(n_alternatif)] + [skor_user[j]]
        akar_kuadrat.append(math.sqrt(sum(v**2 for v in kolom)))

    matriks_normal = []
    for i in range(n_alternatif):
        baris = [matriks[i][j] / akar_kuadrat[j] if akar_kuadrat[j] > 0 else 0
                 for j in range(n_kriteria)]
        matriks_normal.append(baris)

    skor_user_normal = [skor_user[j] / akar_kuadrat[j] if akar_kuadrat[j] > 0 else 0
                        for j in range(n_kriteria)]

    # Langkah 2 — Matriks Berbobot
    matriks_berbobot = []
    for i in range(n_alternatif):
        baris = [matriks_normal[i][j] * BOBOT_AHP[j] for j in range(n_kriteria)]
        matriks_berbobot.append(baris)

    skor_user_berbobot = [skor_user_normal[j] * BOBOT_AHP[j] for j in range(n_kriteria)]

    # Langkah 3 — Solusi Ideal Positif (A+) dan Negatif (A-)
    # A+ = max tiap kolom dari semua alternatif + user
    a_plus = []
    a_minus = []
    for j in range(n_kriteria):
        semua_nilai = [matriks_berbobot[i][j] for i in range(n_alternatif)] + [skor_user_berbobot[j]]
        a_plus.append(max(semua_nilai))
        a_minus.append(min(semua_nilai))

    # Langkah 4 — Jarak Euclidean
    hasil = []
    for i in range(n_alternatif):
        d_plus = math.sqrt(sum((matriks_berbobot[i][j] - a_plus[j])**2 for j in range(n_kriteria)))
        d_minus = math.sqrt(sum((matriks_berbobot[i][j] - a_minus[j])**2 for j in range(n_kriteria)))

        # Langkah 5 — Skor Preferensi Ci
        ci = d_minus / (d_plus + d_minus) if (d_plus + d_minus) > 0 else 0

        hasil.append({
            'kode': STRATEGI[i]['kode'],
            'nama': STRATEGI[i]['nama'],
            'ci': round(ci, 4),
            'd_plus': round(d_plus, 4),
            'd_minus': round(d_minus, 4),
        })

    # Langkah 6 — Ranking (Ci tertinggi = terbaik)
    hasil.sort(key=lambda x: x['ci'], reverse=True)
    for rank, item in enumerate(hasil, 1):
        item['rank'] = rank

    return hasil

def get_label_interpretasi(ci):
    """Konversi nilai Ci ke label interpretasi."""
    if ci >= 0.70:
        return 'Sangat Direkomendasikan'
    elif ci >= 0.55:
        return 'Direkomendasikan'
    elif ci >= 0.40:
        return 'Cukup Sesuai'
    else:
        return 'Kurang Sesuai'
