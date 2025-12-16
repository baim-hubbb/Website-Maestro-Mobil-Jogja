from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.models import Cars, CarSpecs, db

karyawan_bp = Blueprint('karyawan', __name__, url_prefix='/karyawan')

# DASHBOARD
@karyawan_bp.route('/dashboard')
@login_required
def dashboard():
    cars = Cars.query.all()
    return render_template('karyawan/dashboard.html', user=current_user, cars=cars)

# UPDATE / CREATE SPESIFIKASI
@karyawan_bp.route('/specs/<int:car_id>', methods=['POST'])
@login_required
def update_specs(car_id):
    specs = CarSpecs.query.filter_by(car_id=car_id).first()

    # Jika spesifikasi belum ada → buat baru
    if not specs:
        specs = CarSpecs(car_id=car_id)
        db.session.add(specs)

    # Update field sesuai struktur tabel car_specs
    specs.mesin = request.form.get('mesin')
    specs.transmisi = request.form.get('transmisi')
    specs.bahan_bakar = request.form.get('bahan_bakar')
    specs.warna = request.form.get('warna')
    specs.fitur = request.form.get('fitur')
    specs.catatan = request.form.get('catatan')

    db.session.commit()
    return redirect(url_for("karyawan.dashboard"))
