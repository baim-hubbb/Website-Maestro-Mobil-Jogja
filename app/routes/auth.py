from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user
from werkzeug.security import generate_password_hash
from app import db
from app.models import User

auth_bp = Blueprint('auth', __name__)

# REGISTER
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'customer')

        existing = User.query.filter_by(email=email).first()
        if existing:
            flash("Email sudah terdaftar!", "danger")
            return redirect(url_for('auth.register'))

        new_user = User(
            name=name,
            email=email,
            role=role,
            password_hash=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        flash("Registrasi berhasil!", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash("Email atau password salah", "danger")
            return redirect(url_for('auth.login'))

        login_user(user)

        # Redirect sesuai role
        if user.role == "admin":
            return redirect(url_for('admin.dashboard'))
        elif user.role == "owner":
            return redirect(url_for('owner.forecast'))
        elif user.role == "karyawan":
            return redirect(url_for('karyawan.dashboard'))
        else:
            return redirect(url_for('customer.dashboard'))

    return render_template("auth/login.html")

@auth_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))   # kembali ke halaman base