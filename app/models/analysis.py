from app import db
from datetime import datetime
import json

class AnalysisSession(db.Model):
    __tablename__ = 'analysis_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # pending, processing, done, error

    # Profil Bisnis (Step 1)
    nama_bisnis = db.Column(db.String(200))
    jenis_usaha = db.Column(db.String(100))
    lokasi_usaha = db.Column(db.String(200))
    target_konsumen = db.Column(db.String(100))
    modal_awal = db.Column(db.Float)
    pengalaman_bisnis = db.Column(db.String(100))

    # Input dimensi (JSON string)
    dimensi_input_json = db.Column(db.Text)

    # Hasil AHP
    ahp_skor_json = db.Column(db.Text)

    # Hasil NLP
    nlp_hasil_json = db.Column(db.Text)

    # Hasil TOPSIS
    topsis_ranking_json = db.Column(db.Text)

    # Output AI
    rekomendasi_teks = db.Column(db.Text)
    bmc_json = db.Column(db.Text)

    # Proyeksi Keuangan
    bep_bulan = db.Column(db.Float)
    roi_persen = db.Column(db.Float)
    biaya_ops_per_bulan = db.Column(db.Float)

    def get_dimensi_input(self):
        return json.loads(self.dimensi_input_json) if self.dimensi_input_json else {}

    def get_ahp_skor(self):
        return json.loads(self.ahp_skor_json) if self.ahp_skor_json else {}

    def get_nlp_hasil(self):
        return json.loads(self.nlp_hasil_json) if self.nlp_hasil_json else {}

    def get_topsis_ranking(self):
        return json.loads(self.topsis_ranking_json) if self.topsis_ranking_json else []

    def get_bmc(self):
        return json.loads(self.bmc_json) if self.bmc_json else {}

    def to_dict(self):
        return {
            'id': self.id,
            'created_at': self.created_at.isoformat(),
            'status': self.status,
            'profil': {
                'nama_bisnis': self.nama_bisnis,
                'jenis_usaha': self.jenis_usaha,
                'lokasi_usaha': self.lokasi_usaha,
                'target_konsumen': self.target_konsumen,
                'modal_awal': self.modal_awal,
                'pengalaman_bisnis': self.pengalaman_bisnis,
            },
            'ahp': self.get_ahp_skor(),
            'nlp': self.get_nlp_hasil(),
            'topsis': self.get_topsis_ranking(),
            'rekomendasi_teks': self.rekomendasi_teks,
            'bmc': self.get_bmc(),
            'proyeksi_keuangan': {
                'biaya_ops_per_bulan': self.biaya_ops_per_bulan,
                'bep_bulan': self.bep_bulan,
                'roi_persen': self.roi_persen,
            }
        }
