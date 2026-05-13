import json
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.analysis import AnalysisSession
from app.services.ahp import hitung_skor_dimensi, hitung_skor_agregat, get_bobot_dict
from app.services.topsis import jalankan_topsis, get_label_interpretasi
from app.services.claude_service import analisis_nlp_semua_dimensi, generate_rekomendasi, generate_bmc
from app.services.financial import hitung_proyeksi_keuangan

api_bp = Blueprint('api', __name__)


@api_bp.route('/analysis/submit', methods=['POST'])
@login_required
def submit_analysis():
    """
    Terima data form 7 langkah, jalankan pipeline AHP + NLP + TOPSIS + BMC + BEP.
    Urutan sesuai Section 10.2 spesifikasi.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Data tidak ditemukan'}), 400

        profil = data.get('profil', {})
        dimensi_data = data.get('dimensi', [])

        # Validasi wajib
        required_profil = ['nama_bisnis', 'jenis_usaha', 'lokasi_usaha', 'target_konsumen', 'modal_awal', 'pengalaman_bisnis']
        for field in required_profil:
            if not profil.get(field):
                return jsonify({'error': f'Field profil "{field}" wajib diisi'}), 400

        if len(dimensi_data) < 6:
            return jsonify({'error': 'Semua 6 dimensi harus diisi'}), 400

        for dim in dimensi_data:
            if not dim.get('catatan', '').strip():
                return jsonify({'error': f'Catatan untuk dimensi wajib diisi'}), 400

        # Buat sesi analisis baru
        session = AnalysisSession(
            user_id=current_user.id,
            status='processing',
            nama_bisnis=profil.get('nama_bisnis'),
            jenis_usaha=profil.get('jenis_usaha'),
            lokasi_usaha=profil.get('lokasi_usaha'),
            target_konsumen=profil.get('target_konsumen'),
            modal_awal=float(profil.get('modal_awal', 0)),
            pengalaman_bisnis=profil.get('pengalaman_bisnis'),
            dimensi_input_json=json.dumps(dimensi_data),
        )
        db.session.add(session)
        db.session.commit()

        # ── Step 1: Hitung skor AHP per dimensi ──────────────────
        skor_per_dimensi = hitung_skor_dimensi(dimensi_data)
        bobot = get_bobot_dict()

        # ── Step 2: Analisis NLP (mock / real Claude API) ─────────
        nlp_hasil = analisis_nlp_semua_dimensi(dimensi_data, skor_per_dimensi)

        # ── Step 3: Terapkan adjustment_factor ───────────────────
        skor_final = {}
        adjustment_map = {r['dimensi']: r['adjustment_factor'] for r in nlp_hasil}
        for key, skor in skor_per_dimensi.items():
            adj = adjustment_map.get(key, 1.0)
            skor_final[key] = round(skor * adj, 4)

        # ── Step 4: TOPSIS ranking ────────────────────────────────
        topsis_ranking = jalankan_topsis(skor_final)
        for item in topsis_ranking:
            item['label'] = get_label_interpretasi(item['ci'])

        # ── Step 5: Rekomendasi strategi teks ─────────────────────
        rekomendasi_teks = generate_rekomendasi(profil, topsis_ranking, skor_final)

        # ── Step 6: Business Model Canvas ─────────────────────────
        bmc = generate_bmc(profil, topsis_ranking, skor_final)

        # ── Step 7: Proyeksi Keuangan BEP & ROI ──────────────────
        biaya_ops = None
        for dim in dimensi_data:
            if dim.get('biaya_ops') is not None:
                biaya_ops = float(dim['biaya_ops'])
                break
        proyeksi = hitung_proyeksi_keuangan(profil.get('modal_awal'), biaya_ops)

        # ── Simpan ke database ────────────────────────────────────
        skor_agregat = hitung_skor_agregat(skor_final)

        session.status = 'done'
        session.ahp_skor_json = json.dumps({
            'skor_per_dimensi': skor_per_dimensi,
            'skor_final_dimensi': skor_final,
            'skor_agregat': skor_agregat,
            'bobot': bobot,
        })
        session.nlp_hasil_json = json.dumps(nlp_hasil)
        session.topsis_ranking_json = json.dumps(topsis_ranking)
        session.rekomendasi_teks = rekomendasi_teks
        session.bmc_json = json.dumps(bmc)
        session.biaya_ops_per_bulan = biaya_ops
        session.bep_bulan = proyeksi.get('bep_bulan')
        session.roi_persen = proyeksi.get('roi_persen')
        db.session.commit()

        return jsonify({
            'success': True,
            'session_id': session.id,
            'redirect': f'/result/{session.id}'
        })

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Terjadi kesalahan: {str(e)}'}), 500


@api_bp.route('/analysis/<int:session_id>/result', methods=['GET'])
@login_required
def get_result(session_id):
    session = AnalysisSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()
    return jsonify(session.to_dict())


@api_bp.route('/analysis/history', methods=['GET'])
@login_required
def get_history():
    sessions = AnalysisSession.query.filter_by(
        user_id=current_user.id
    ).order_by(AnalysisSession.created_at.desc()).limit(20).all()
    return jsonify([{
        'id': s.id,
        'nama_bisnis': s.nama_bisnis,
        'jenis_usaha': s.jenis_usaha,
        'status': s.status,
        'created_at': s.created_at.isoformat(),
    } for s in sessions])


@api_bp.route('/analysis/<int:session_id>/delete', methods=['DELETE'])
@login_required
def delete_analysis(session_id):
    session = AnalysisSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()
    db.session.delete(session)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Analisis berhasil dihapus.'})


@api_bp.route('/analysis/<int:session_id>/export-pdf', methods=['GET'])
@login_required
def export_pdf(session_id):
    """Generate printable HTML report untuk di-print/save as PDF dari browser."""
    from flask import render_template
    session = AnalysisSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()
    data = session.to_dict()

    topsis = data.get('topsis', [])
    top_strategi = topsis[0] if topsis else {}
    ahp = data.get('ahp', {})
    pf = data.get('proyeksi_keuangan', {})
    bmc = data.get('bmc', {})
    nlp = data.get('nlp', [])

    dim_labels = [
        'Potensi Pasar', 'Kelayakan Modal', 'Kesiapan Operasional',
        'Analisis Kompetitor', 'Kelayakan Regulasi', 'Tren & Peluang'
    ]
    skor_final = ahp.get('skor_final_dimensi', {})
    dim_keys = ['pasar', 'modal', 'operasional', 'kompetitor', 'regulasi', 'tren']
    bobot_map = {'pasar': '28%', 'modal': '22%', 'operasional': '18%',
                 'kompetitor': '16%', 'regulasi': '10%', 'tren': '6%'}

    return render_template(
        'report_print.html',
        session=session,
        data=data,
        top_strategi=top_strategi,
        topsis=topsis,
        ahp=ahp,
        pf=pf,
        bmc=bmc,
        nlp=nlp,
        dim_labels=dim_labels,
        skor_final=skor_final,
        dim_keys=dim_keys,
        bobot_map=bobot_map,
    )

