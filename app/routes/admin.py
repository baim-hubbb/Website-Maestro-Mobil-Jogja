from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Cars, Sales, db
from datetime import datetime


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if current_user.role != 'admin':
        flash("Hanya admin yang bisa mengakses halaman ini")
        return redirect(url_for('main.index'))

    cars = Cars.query.all()

    # FORM TAMBAH MOBIL
    if 'merk' in request.form:
        new_car = Cars(
            merk=request.form['merk'],
            model=request.form['model'],
            tahun=int(request.form['tahun']),
            harga=int(request.form['harga']),
            jumlah_unit=int(request.form['jumlah_unit'])
        )
        db.session.add(new_car)
        db.session.commit()
        flash("Mobil baru berhasil ditambahkan")
        return redirect(url_for('admin.dashboard'))

    # FORM TAMBAH PENJUALAN
    if 'car_id' in request.form:
        car_id = int(request.form['car_id'])
        tanggal = datetime.strptime(request.form['tanggal'], '%Y-%m-%d')
        jumlah = int(request.form['jumlah_terjual'])

        car = Cars.query.get(car_id)
        if car and car.jumlah_unit >= jumlah:
            sale = Sales(car_id=car_id, tanggal=tanggal, jumlah_terjual=jumlah)
            db.session.add(sale)
            car.jumlah_unit -= jumlah
            db.session.commit()
            flash("Penjualan berhasil ditambahkan dan stok mobil diperbarui")
        else:
            flash("Stok tidak cukup atau mobil tidak ditemukan")
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/dashboard.html', user=current_user, cars=cars)


