from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user, remember=bool(remember))
            next_page = request.args.get('next')
            flash(f'Selamat datang kembali, {user.username}!', 'success')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('Email atau password salah. Silakan coba lagi.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        # Validasi
        errors = []
        if not username or len(username) < 3:
            errors.append('Username minimal 3 karakter.')
        if not email or '@' not in email:
            errors.append('Email tidak valid.')
        if len(password) < 6:
            errors.append('Password minimal 6 karakter.')
        if password != confirm:
            errors.append('Password dan konfirmasi tidak cocok.')
        if User.query.filter_by(email=email).first():
            errors.append('Email sudah terdaftar.')
        if User.query.filter_by(username=username).first():
            errors.append('Username sudah digunakan.')

        if errors:
            for err in errors:
                flash(err, 'danger')
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash('Akun berhasil dibuat! Selamat datang di SI-MAPAN.', 'success')
            return redirect(url_for('main.index'))

    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Anda telah berhasil keluar.', 'info')
    return redirect(url_for('main.index'))
