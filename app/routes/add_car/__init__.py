from flask import Flask, app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)

    # config
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/db_mobil'
    app.config['SECRET_KEY'] = 'secretkey'

    db.init_app(app)

    # login
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    # ==== REGISTER ROUTES ====



    # Tambah mobil (add_car)
    from .add_car import add_car_bp




    return app
