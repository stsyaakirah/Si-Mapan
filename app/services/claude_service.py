"""
Layanan Claude API dengan dukungan Mock Mode.
Mock Mode aktif jika CLAUDE_MOCK_MODE=true di .env atau API key tidak tersedia.
Untuk mengaktifkan API asli: isi CLAUDE_API_KEY di .env dan set CLAUDE_MOCK_MODE=false
"""
import random
import time
from flask import current_app

DIMENSI_NAMA_MAP = {
    'pasar': 'Potensi Pasar',
    'modal': 'Kelayakan Modal',
    'operasional': 'Kesiapan Operasional',
    'kompetitor': 'Analisis Kompetitor',
    'regulasi': 'Kelayakan Regulasi',
    'tren': 'Tren & Peluang Pasar',
}

# ============================================================
# MOCK: Analisis NLP per dimensi
# ============================================================
def _mock_nlp(dimensi_key, catatan, skor_ahp):
    """Generate respons mock NLP yang realistis berdasarkan panjang dan isi catatan."""
    catatan_lower = catatan.lower() if catatan else ''

    # Deteksi sentimen sederhana dari kata kunci
    kata_positif = ['bagus', 'baik', 'yakin', 'siap', 'ramai', 'besar', 'peluang', 'mudah', 'sukses', 'mantap']
    kata_negatif = ['sulit', 'ragu', 'kurang', 'mahal', 'susah', 'tidak', 'belum', 'khawatir', 'takut', 'masalah']

    skor_pos = sum(1 for k in kata_positif if k in catatan_lower)
    skor_neg = sum(1 for k in kata_negatif if k in catatan_lower)

    if skor_pos > skor_neg + 1:
        sentimen = 'positif'
        adjustment = round(random.uniform(1.03, 1.10), 2)
        reasoning = f'Catatan menunjukkan optimisme dan kesiapan pada dimensi {DIMENSI_NAMA_MAP.get(dimensi_key, dimensi_key)}.'
    elif skor_neg > skor_pos + 1:
        sentimen = 'negatif'
        adjustment = round(random.uniform(0.90, 0.97), 2)
        reasoning = f'Terdeteksi kekhawatiran atau ketidakpastian pada dimensi {DIMENSI_NAMA_MAP.get(dimensi_key, dimensi_key)}.'
    else:
        sentimen = 'netral'
        adjustment = 1.0
        reasoning = f'Catatan bersifat netral tanpa indikasi kuat positif maupun negatif.'

    # Ekstrak kata kunci dari catatan
    kata_kunci = [w for w in catatan_lower.split() if len(w) > 4][:3]
    if not kata_kunci:
        kata_kunci = ['analisis', 'bisnis', 'peluang']

    return {
        'dimensi': dimensi_key,
        'sentimen': sentimen,
        'keywords': kata_kunci,
        'risk_flags': ['Modal terbatas'] if sentimen == 'negatif' else [],
        'adjustment_factor': adjustment,
        'reasoning': reasoning,
    }

def _real_nlp(client, dimensi_key, catatan, skor_ahp):
    """Panggil Claude API asli untuk NLP."""
    try:
        prompt = f"""Analisis catatan berikut untuk dimensi {DIMENSI_NAMA_MAP.get(dimensi_key, dimensi_key)} bisnis UMKM:\nCatatan: {catatan}\nSkor kuantitatif saat ini: {skor_ahp}\n\nRespons HANYA dalam format JSON:\n{{\n  "sentiment": "positif" | "netral" | "negatif",\n  "keywords": ["kata1", "kata2", "kata3"],\n  "risk_flags": ["risiko yang terdeteksi jika ada"],\n  "adjustment_factor": 0.85 hingga 1.15,\n  "reasoning": "penjelasan singkat"\n}}"""

        message = client.messages.create(
            model='claude-sonnet-4-6',
            max_tokens=300,
            messages=[{'role': 'user', 'content': prompt}]
        )

        import json
        text = message.content[0].text.strip()
        # Bersihkan markdown code block jika ada
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]

        data = json.loads(text)
        data['dimensi'] = dimensi_key
        # Normalisasi key
        if 'sentiment' in data:
            data['sentimen'] = data.pop('sentiment')
        if 'adjustment_factor' not in data:
            data['adjustment_factor'] = 1.0
        return data
    except Exception as e:
        current_app.logger.warning(f'Claude NLP gagal untuk {dimensi_key}: {e}. Fallback ke mock.')
        return _mock_nlp(dimensi_key, catatan, skor_ahp)

def analisis_nlp_semua_dimensi(dimensi_data, skor_per_dimensi):
    """
    Analisis NLP untuk semua 6 dimensi.
    dimensi_data: list of dict dengan key 'id', 'nama', 'catatan'
    skor_per_dimensi: dict {key: float}
    Returns: list of NLP result per dimensi
    """
    use_mock = current_app.config.get('CLAUDE_MOCK_MODE', True)
    client = None

    if not use_mock:
        try:
            import anthropic
            api_key = current_app.config.get('CLAUDE_API_KEY', '')
            if api_key and not api_key.startswith('sk-ant-placeholder'):
                client = anthropic.Anthropic(api_key=api_key)
            else:
                use_mock = True
        except Exception:
            use_mock = True

    hasil = []
    dimensi_keys = ['pasar', 'modal', 'operasional', 'kompetitor', 'regulasi', 'tren']

    for i, dim in enumerate(dimensi_data):
        key = dimensi_keys[i] if i < len(dimensi_keys) else f'dimensi_{i}'
        catatan = dim.get('catatan', '')
        skor = skor_per_dimensi.get(key, 3.0)

        if use_mock:
            hasil.append(_mock_nlp(key, catatan, skor))
        else:
            hasil.append(_real_nlp(client, key, catatan, skor))

    return hasil

# ============================================================
# Rekomendasi Strategi Teks
# ============================================================
def _mock_rekomendasi(profil, topsis_ranking, skor_final):
    """Generate teks rekomendasi mock yang informatif."""
    strategi_terpilih = topsis_ranking[0] if topsis_ranking else {'nama': 'Diferensiasi', 'kode': 'S2', 'ci': 0.65}
    nama_bisnis = profil.get('nama_bisnis', 'bisnis Anda')
    jenis = profil.get('jenis_usaha', '')
    lokasi = profil.get('lokasi_usaha', '')

    return f"""## Rekomendasi Strategi: {strategi_terpilih['nama']}

**Strategi {strategi_terpilih['kode']} — {strategi_terpilih['nama']}** dipilih sebagai strategi terbaik untuk **{nama_bisnis}** dengan skor kesesuaian {round(strategi_terpilih.get('ci', 0) * 100, 1)}%.

### Mengapa Strategi Ini Paling Cocok?
Berdasarkan analisis profil bisnis Anda di sektor **{jenis}** yang berlokasi di **{lokasi}**, strategi ini paling selaras dengan kondisi pasar, modal, dan kesiapan operasional yang telah Anda miliki saat ini.

### Langkah Konkret 3 Bulan Pertama
1. **Bulan 1** — Finalkan konsep produk/layanan dan lakukan riset pasar lokal di {lokasi}. Identifikasi minimal 10 calon pelanggan potensial.
2. **Bulan 2** — Luncurkan pilot/uji coba terbatas. Kumpulkan feedback dan lakukan perbaikan iteratif pada produk atau layanan Anda.
3. **Bulan 3** — Evaluasi hasil pilot, hitung cash flow aktual vs proyeksi, dan tentukan skala ekspansi berdasarkan data nyata.

### Dimensi yang Perlu Diperkuat
- **Kelayakan Modal**: Pastikan ada cadangan dana minimal 3 bulan operasional sebelum pendapatan stabil.
- **Kesiapan Operasional**: Siapkan SOP dasar untuk menjaga konsistensi kualitas produk/layanan.

### Peringatan Risiko
- Pantau kondisi kompetitor secara berkala, minimal setiap 2 minggu.
- Hindari ekspansi terlalu cepat sebelum model bisnis terbukti menghasilkan profit.

---
*Rekomendasi ini dihasilkan berdasarkan data analisis AHP+TOPSIS. Konsultasikan keputusan bisnis final dengan ahli atau mentor UMKM setempat.*"""

def _real_rekomendasi(client, profil, topsis_ranking, skor_final):
    """Panggil Claude API asli untuk rekomendasi strategi."""
    try:
        strategi_terpilih = topsis_ranking[0]
        skor_str = ', '.join([f"{k}={round(v, 2)}" for k, v in skor_final.items()])

        prompt = f"""Berikut adalah hasil analisis bisnis pengguna:
- Nama bisnis: {profil.get('nama_bisnis')}
- Jenis usaha: {profil.get('jenis_usaha')}
- Lokasi: {profil.get('lokasi_usaha')}
- Strategi terpilih (TOPSIS): {strategi_terpilih['kode']} - {strategi_terpilih['nama']} dengan skor Ci = {strategi_terpilih['ci']}
- Skor per dimensi: {skor_str}

Berikan rekomendasi mencakup:
1. Mengapa strategi ini paling cocok
2. Langkah konkret 3 bulan pertama
3. Dimensi yang perlu diperkuat beserta caranya
4. Peringatan risiko

Gunakan format Markdown dengan heading dan bullet points. Gunakan bahasa Indonesia yang mudah dipahami."""

        message = client.messages.create(
            model='claude-sonnet-4-6',
            max_tokens=1000,
            system='Kamu adalah konsultan bisnis UMKM Indonesia yang berpengalaman. Berikan rekomendasi yang praktis, spesifik, dan dapat langsung dieksekusi.',
            messages=[{'role': 'user', 'content': prompt}]
        )
        return message.content[0].text
    except Exception as e:
        current_app.logger.warning(f'Claude rekomendasi gagal: {e}. Fallback ke mock.')
        return _mock_rekomendasi(profil, topsis_ranking, skor_final)

def generate_rekomendasi(profil, topsis_ranking, skor_final):
    """Generate rekomendasi strategi teks."""
    use_mock = current_app.config.get('CLAUDE_MOCK_MODE', True)
    client = None

    if not use_mock:
        try:
            import anthropic
            api_key = current_app.config.get('CLAUDE_API_KEY', '')
            if api_key and not api_key.startswith('sk-ant-placeholder'):
                client = anthropic.Anthropic(api_key=api_key)
            else:
                use_mock = True
        except Exception:
            use_mock = True

    if use_mock or client is None:
        return _mock_rekomendasi(profil, topsis_ranking, skor_final)
    return _real_rekomendasi(client, profil, topsis_ranking, skor_final)

# ============================================================
# Business Model Canvas (BMC)
# ============================================================
def _mock_bmc(profil, strategi_terpilih, skor_final):
    """Generate 9 blok BMC berdasarkan profil dan strategi."""
    nama = profil.get('nama_bisnis', 'Bisnis Anda')
    jenis = profil.get('jenis_usaha', 'Produk/Jasa')
    target = profil.get('target_konsumen', 'Konsumen Umum')
    lokasi = profil.get('lokasi_usaha', 'Indonesia')
    strategi = strategi_terpilih.get('nama', 'Diferensiasi')

    return {
        'customer_segments': f'Segmen utama: {target} di area {lokasi}. Fokus pada konsumen yang membutuhkan {jenis} berkualitas dengan nilai tambah sesuai strategi {strategi}.',
        'value_propositions': f'Menawarkan {jenis} yang unik dan bernilai tinggi bagi {target}. Keunggulan kompetitif melalui kualitas, layanan, dan inovasi yang konsisten.',
        'channels': f'Penjualan langsung di {lokasi}, media sosial (Instagram, WhatsApp Business), marketplace online (Tokopedia/Shopee), dan referral dari pelanggan setia.',
        'customer_relationships': f'Hubungan personal dengan pelanggan melalui layanan responsif. Program loyalitas, follow-up pasca pembelian, dan komunitas pelanggan aktif.',
        'revenue_streams': f'Penjualan langsung {jenis}. Berpotensi dikembangkan ke langganan/subscription, paket bundling, atau produk turunan sesuai tren pasar.',
        'key_resources': f'SDM terlatih, peralatan produksi/operasional, lokasi usaha di {lokasi}, modal awal, dan jaringan supplier yang andal.',
        'key_activities': f'Produksi/penyediaan {jenis}, pemasaran digital, pengelolaan pesanan dan pengiriman, kontrol kualitas, dan pengembangan produk berkelanjutan.',
        'key_partnerships': f'Supplier bahan baku/produk, mitra logistik dan pengiriman, platform digital (marketplace), komunitas UMKM lokal, dan pembina usaha (Dinas UMKM).',
        'cost_structure': f'Biaya produksi/operasional bulanan, gaji SDM, sewa lokasi (jika ada), biaya pemasaran digital, dan modal kerja cadangan minimal 3 bulan.',
    }

def generate_bmc(profil, topsis_ranking, skor_final):
    """Generate Business Model Canvas."""
    strategi_terpilih = topsis_ranking[0] if topsis_ranking else {'nama': 'Diferensiasi'}

    use_mock = current_app.config.get('CLAUDE_MOCK_MODE', True)
    if not use_mock:
        try:
            import anthropic
            api_key = current_app.config.get('CLAUDE_API_KEY', '')
            if api_key and not api_key.startswith('sk-ant-placeholder'):
                client = anthropic.Anthropic(api_key=api_key)
                return _real_bmc(client, profil, strategi_terpilih, skor_final)
        except Exception as e:
            current_app.logger.warning(f'Claude BMC gagal: {e}. Fallback ke mock.')

    return _mock_bmc(profil, strategi_terpilih, skor_final)

def _real_bmc(client, profil, strategi_terpilih, skor_final):
    """Panggil Claude API untuk generate BMC."""
    try:
        prompt = f"""Buat Business Model Canvas (BMC) untuk bisnis berikut:
- Nama: {profil.get('nama_bisnis')}
- Jenis: {profil.get('jenis_usaha')}
- Lokasi: {profil.get('lokasi_usaha')}
- Target: {profil.get('target_konsumen')}
- Strategi: {strategi_terpilih.get('nama')}

Balas HANYA dalam format JSON dengan 9 key berikut (isi setiap key dengan 2-3 kalimat):
customer_segments, value_propositions, channels, customer_relationships, revenue_streams, key_resources, key_activities, key_partnerships, cost_structure"""

        message = client.messages.create(
            model='claude-sonnet-4-6', max_tokens=1000,
            system='Kamu adalah konsultan bisnis UMKM Indonesia.',
            messages=[{'role': 'user', 'content': prompt}]
        )
        import json
        text = message.content[0].text.strip()
        if text.startswith('```'):
            text = text.split('```')[1]
            if text.startswith('json'):
                text = text[4:]
        return json.loads(text)
    except Exception as e:
        current_app.logger.warning(f'Claude BMC real gagal: {e}')
        return _mock_bmc(profil, strategi_terpilih, skor_final)
