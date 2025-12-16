from flask_socketio import SocketIO
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
import os

# --- Inisialisasi ekstensi ---
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
socketio = SocketIO()  # inisialisasi sekali di sini

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')

    # --- Config ---
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev-secret'),
        SQLALCHEMY_DATABASE_URI='mysql+pymysql://root:@localhost:3306/maestro',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    # --- Init ekstensi ---
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    socketio.init_app(app, cors_allowed_origins="*")  # CORS di sini

    # --- User loader ---
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # --- Register Blueprints ---
    from .routes.main import main_bp
    from .routes.auth import auth_bp
    from .routes.admin import admin_bp
    from .routes.customer import customer_bp
    from .routes.owner import owner_bp
    from .routes.karyawan import karyawan_bp
    from .routes.add_car.add_car import add_car_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(customer_bp, url_prefix='/customer')
    app.register_blueprint(owner_bp, url_prefix='/owner')
    app.register_blueprint(karyawan_bp, url_prefix='/karyawan')
    app.register_blueprint(add_car_bp, url_prefix='/admin')

    return app
