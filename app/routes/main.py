from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models.analysis import AnalysisSession

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/analyze')
@login_required
def analyze():
    return render_template('wizard.html')

@main_bp.route('/result/<int:session_id>')
@login_required
def result(session_id):
    session = AnalysisSession.query.filter_by(
        id=session_id, user_id=current_user.id
    ).first_or_404()
    return render_template('dashboard.html', session=session, data=session.to_dict())

@main_bp.route('/history')
@login_required
def history():
    sessions = AnalysisSession.query.filter_by(
        user_id=current_user.id, status='done'
    ).order_by(AnalysisSession.created_at.desc()).all()
    return render_template('history.html', sessions=sessions)
