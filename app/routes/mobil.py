from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required
from app import db
from app.models import Cars

mobil_bp = Blueprint('mobil', __name__, url_prefix='/admin/mobil')

# LIST MOBIL — tampil di dashboard admin
@mobil_bp.route('/')
@login_required
def index():
    cars = Cars.query.all()
    return render_template('admin/mobil_list.html', cars=cars)

# TAMBAH MOBIL
@mobil_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        car = Cars(
            title=request.form['title'],
            brand=request.form['brand'],
            model=request.form['model'],
            year=request.form['year'],
            price=request.form['price']
        )
        db.session.add(car)
        db.session.commit()
        return redirect(url_for('mobil.index'))
    return render_template('admin/mobil_add.html')

# HAPUS MOBIL
@mobil_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    car = Cars.query.get_or_404(id)
    db.session.delete(car)
    db.session.commit()
    return redirect(url_for('mobil.index'))
