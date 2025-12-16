from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Cars, Sales, db

customer_bp = Blueprint('customer', __name__, url_prefix='/customer')

@customer_bp.route('/')
@login_required
def dashboard():
    cars = Cars.query.all()
        # Mobil terbaru (5 mobil berdasarkan created_at)
    latest_cars = Cars.query.order_by(Cars.created_at.desc()).limit(5).all()

    # Mobil paling laku (5 mobil berdasarkan total penjualan)
    best_selling = (
        db.session.query(Cars, db.func.sum(Sales.jumlah_terjual).label("total_sales"))
        .join(Sales, Cars.id == Sales.car_id, isouter=True)
        .group_by(Cars.id)
        .order_by(db.desc("total_sales"))
        .limit(5)
        .all()
    )

    return render_template(
        "home.html",
        latest_cars=latest_cars,
        best_selling=best_selling
 

    )