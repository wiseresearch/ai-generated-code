from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from .config import config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
bcrypt = Bcrypt()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    from .models.user import User
    from .models.patient import Patient
    from .models.doctor import Doctor
    from .models.appointment import Appointment
    from .models.consultation import Consultation

    with app.app_context():
        db.create_all()

    from .routes.auth import auth_bp
    from .routes.users import users_bp
    from .routes.patients import patients_bp
    from .routes.doctors import doctors_bp
    from .routes.appointments import appointments_bp
    from .routes.consultations import consultations_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(consultations_bp)

    return app
