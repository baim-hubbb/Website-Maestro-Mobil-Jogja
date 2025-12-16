from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import current_user, login_required
from app import db
from ..models import CarSpecs, Cars, Chat, User, Sales

main_bp = Blueprint('main', __name__)



@main_bp.route('/')
def index():
    # Jika sudah login → arahkan sesuai role
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'owner':
            return redirect(url_for('owner.forecast'))
        elif current_user.role == 'karyawan':
            return redirect(url_for('karyawan.dashboard'))
        else:
            return redirect(url_for('customer.dashboard'))
    # Mobil terbaru
    latest_cars = Cars.query.order_by(Cars.created_at.desc()).limit(5).all()

    # Mobil paling laku
    best_selling = (
        db.session.query(
            Cars,
            db.func.coalesce(db.func.sum(Sales.jumlah_terjual), 0).label("total_sales")
        )
        .outerjoin(Sales, Cars.id == Sales.car_id)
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





@main_bp.route('/about')
def about():
    profile = {
        'long_description': 'Maestro Mobil Jogja berdiri sejak 2010...',
        'history': 'Didirikan oleh ...',
        'vision': ['Menjadi...'],
    }
    team = []
    advantages = ['Garansi mesin 6 bulan', 'Cek dokumen lengkap']
    return render_template('about.html', profile=profile, team=team, advantages=advantages)


@main_bp.route('/listing')
def listing():
    search = request.args.get('search', '').strip()
    tahun_filter = request.args.get('tahun')
    transmisi_filter = request.args.get('transmisi')

    query = Cars.query

    # Filter pencarian merk atau model
    if search:
        query = query.filter((Cars.merk.ilike(f'%{search}%')) | (Cars.model.ilike(f'%{search}%')))

    # Filter tahun ≥ tahun_filter
    if tahun_filter:
        query = query.filter(Cars.tahun >= int(tahun_filter))

    # Filter transmisi
    if transmisi_filter:
        query = query.join(CarSpecs)
        if transmisi_filter.lower() == 'manual':
            query = query.filter(CarSpecs.transmisi.ilike('%Manual%'))
        elif transmisi_filter.lower() in ['otomatis', 'automatic']:
            query = query.filter(CarSpecs.transmisi.ilike('%Automatic%'))

    cars = query.all()

    return render_template('listing.html', cars=cars)

@main_bp.route('/detail/<int:car_id>')
def detail(car_id):
    car = Cars.query.get_or_404(car_id)
    specs = CarSpecs.query.filter_by(car_id=car_id).first()

    return render_template('detail.html', car=car, specs=specs)


@main_bp.route('/services')
def services():
    return render_template('services.html')


@main_bp.route('/contact')
def contact():
    return render_template('contact.html')


@main_bp.route('/locations')
def locations():
    lokasi = [{'nama':'Showroom Utama','alamat':'Jl. Contoh No.123'}]
    return render_template('locations.html', lokasi=lokasi)


@main_bp.route('/chat', methods=['GET', 'POST'])
@login_required
def chat():
    # --- Admin ---
    if current_user.role == 'admin':
        users = User.query.filter_by(role='customer').all()
        selected_customer_id = request.args.get('customer_id', type=int)
        messages = []

        if selected_customer_id:
            # POST dari admin untuk mengirim pesan ke customer
            if request.method == 'POST':
                msg_text = request.form.get('message')
                if msg_text:
                    msg = Chat(
                        sender_id=current_user.id,
                        receiver_id=selected_customer_id,
                        message=msg_text
                    )
                    db.session.add(msg)
                    db.session.commit()
                    return redirect(url_for('main.chat', customer_id=selected_customer_id))

            # Ambil riwayat chat dengan customer yang dipilih
            messages = Chat.query.filter(
                ((Chat.sender_id == selected_customer_id) & (Chat.receiver_id == current_user.id)) |
                ((Chat.sender_id == current_user.id) & (Chat.receiver_id == selected_customer_id))
            ).order_by(Chat.created_at).all()

        return render_template(
            'chat.html',
            role='admin',
            users=users,
            messages=messages,
            selected_customer_id=selected_customer_id
        )

    # --- Customer ---
    elif current_user.role == 'customer':
        admin_user = User.query.filter_by(role='admin').first()
        messages = []

        if request.method == 'POST':
            msg_text = request.form.get('message')
            if msg_text:
                msg = Chat(
                    sender_id=current_user.id,
                    receiver_id=admin_user.id,
                    message=msg_text
                )
                db.session.add(msg)
                db.session.commit()
                return redirect(url_for('main.chat'))

        # Ambil semua chat antara customer dan admin
        messages = Chat.query.filter(
            ((Chat.sender_id == current_user.id) & (Chat.receiver_id == admin_user.id)) |
            ((Chat.sender_id == admin_user.id) & (Chat.receiver_id == current_user.id))
        ).order_by(Chat.created_at).all()

        return render_template(
            'chat.html',
            role='customer',
            messages=messages
        )