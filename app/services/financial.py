"""
Kalkulasi proyeksi keuangan: BEP dan ROI
Sesuai formula di Section 10.3 spesifikasi dokumen.
"""

def hitung_proyeksi_keuangan(modal_awal, biaya_ops_per_bulan):
    """
    Hitung proyeksi BEP dan ROI.

    Formula BEP (asumsi margin 30%):
      pendapatan_target = biaya_ops / 0.30
      bep_bulan = modal_awal / (pendapatan_target - biaya_ops)

    Formula ROI (12 bulan):
      laba_bersih = (pendapatan_target - biaya_ops) x 12 - modal_awal
      roi_persen = (laba_bersih / modal_awal) x 100
    """
    if not modal_awal or not biaya_ops_per_bulan:
        return {
            'modal_awal': 0,
            'biaya_ops_per_bulan': 0,
            'pendapatan_target_per_bulan': 0,
            'keuntungan_per_bulan': 0,
            'bep_bulan': None,
            'roi_persen': None,
            'laba_bersih_12_bulan': None,
            'error': 'Data modal atau biaya operasional tidak lengkap.'
        }

    modal_awal = float(modal_awal)
    biaya_ops = float(biaya_ops_per_bulan)

    # Asumsi margin 30%
    pendapatan_target = biaya_ops / 0.30
    keuntungan_per_bulan = pendapatan_target - biaya_ops

    if keuntungan_per_bulan <= 0:
        bep_bulan = None
        roi_persen = None
        laba_12 = None
    else:
        bep_bulan = round(modal_awal / keuntungan_per_bulan, 1)
        laba_12 = (keuntungan_per_bulan * 12) - modal_awal
        roi_persen = round((laba_12 / modal_awal) * 100, 1) if modal_awal > 0 else 0

    # Data untuk grafik BEP (proyeksi 24 bulan)
    grafik_bep = []
    for bulan in range(0, 25):
        pendapatan_kum = pendapatan_target * bulan
        biaya_kum = modal_awal + (biaya_ops * bulan)
        grafik_bep.append({
            'bulan': bulan,
            'pendapatan_kumulatif': round(pendapatan_kum, 0),
            'biaya_kumulatif': round(biaya_kum, 0),
        })

    return {
        'modal_awal': modal_awal,
        'biaya_ops_per_bulan': biaya_ops,
        'pendapatan_target_per_bulan': round(pendapatan_target, 0),
        'keuntungan_per_bulan': round(keuntungan_per_bulan, 0),
        'bep_bulan': bep_bulan,
        'roi_persen': roi_persen,
        'laba_bersih_12_bulan': round(laba_12, 0) if laba_12 is not None else None,
        'grafik_bep': grafik_bep,
        'disclaimer': 'Proyeksi ini adalah estimasi berdasarkan asumsi margin 30%. Hasil aktual dapat berbeda.'
    }


def format_rupiah(angka):
    """Format angka ke format Rupiah Indonesia."""
    if angka is None:
        return 'N/A'
    try:
        return f"Rp {int(angka):,}".replace(',', '.')
    except (ValueError, TypeError):
        return 'N/A'
