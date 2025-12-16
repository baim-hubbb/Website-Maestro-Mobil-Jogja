from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from app.models import Cars, db

add_car_bp = Blueprint('add_car', __name__, url_prefix='/admin')

# DASHBOARD (HANYA MENAMPILKAN DATA)
@add_car_bp.route('/dashboard')
@login_required
def dashboard():
    cars = Cars.query.all()
    return render_template('admin/dashboard.html', user=current_user, cars=cars)


# CREATE MOBIL
@add_car_bp.route('/add_car', methods=['POST'])
@login_required
def add_car():
    new_car = Cars(
        merk=request.form['merk'],
        model=request.form['model'],
        tahun=request.form['tahun'],
        harga=request.form['harga'],
        jumlah_unit=request.form['jumlah_unit']
    )
    db.session.add(new_car)
    db.session.commit()

    return redirect(url_for('admin.dashboard'))


# UPDATE MOBIL
@add_car_bp.route("/update/<int:id>", methods=["POST"])
@login_required
def update_car(id):
    car = Cars.query.get(id)
    car.merk = request.form['merk']
    car.model = request.form['model']
    car.tahun = request.form['tahun']
    car.harga = request.form['harga']
    car.jumlah_unit = request.form['jumlah_unit']
    db.session.commit()
    return redirect(url_for("admin.dashboard"))


# DELETE MOBIL
@add_car_bp.route("/delete/<int:id>")
@login_required
def delete_car(id):
    car = Cars.query.get(id)
    db.session.delete(car)
    db.session.commit()
    return redirect(url_for("admin.dashboard"))
