"""
Modèles SQLAlchemy — Panel ADM.
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(80),  unique=True, nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    password_hash= db.Column(db.String(256), nullable=False)
    role         = db.Column(db.String(20),  default='user', nullable=False)
    is_active    = db.Column(db.Boolean, default=True, nullable=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    last_login   = db.Column(db.DateTime, nullable=True)

    alerts       = db.relationship('Alert',      backref='creator',  lazy='dynamic', foreign_keys='Alert.created_by')
    command_logs = db.relationship('CommandLog', backref='executor', lazy='dynamic', foreign_keys='CommandLog.user_id')

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.username}>'


class Server(db.Model):
    __tablename__ = 'servers'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False, unique=True)
    ip_address  = db.Column(db.String(15),  nullable=False)
    os_type     = db.Column(db.String(50),  default='Linux')
    environment = db.Column(db.String(20),  default='production')
    status      = db.Column(db.String(20),  default='online')
    description = db.Column(db.Text, nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    metrics = db.relationship('ServerMetric', backref='server', lazy='dynamic',
                              cascade='all, delete-orphan',
                              order_by='ServerMetric.timestamp.desc()')
    alerts  = db.relationship('Alert', backref='server', lazy='dynamic',
                              foreign_keys='Alert.server_id')

    def get_latest_metric(self):
        return self.metrics.order_by(ServerMetric.timestamp.desc()).first()

    def __repr__(self):
        return f'<Server {self.name}>'


class ServerMetric(db.Model):
    __tablename__ = 'server_metrics'

    id           = db.Column(db.Integer, primary_key=True)
    server_id    = db.Column(db.Integer, db.ForeignKey('servers.id'), nullable=False)
    cpu_usage    = db.Column(db.Float, nullable=False)
    memory_usage = db.Column(db.Float, nullable=False)
    disk_usage   = db.Column(db.Float, nullable=False)
    network_in   = db.Column(db.Float, default=0.0)
    network_out  = db.Column(db.Float, default=0.0)
    timestamp    = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<Metric srv={self.server_id} t={self.timestamp}>'


class Alert(db.Model):
    __tablename__ = 'alerts'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    metric_type = db.Column(db.String(30),  nullable=False)
    threshold   = db.Column(db.Float, nullable=False)
    operator    = db.Column(db.String(5),   nullable=False)
    severity    = db.Column(db.String(10),  default='warning')
    is_active   = db.Column(db.Boolean, default=True)
    server_id   = db.Column(db.Integer, db.ForeignKey('servers.id'), nullable=True)
    created_by  = db.Column(db.Integer, db.ForeignKey('users.id'),   nullable=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    logs = db.relationship('AlertLog', backref='alert', lazy='dynamic',
                           cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Alert {self.name}>'


class AlertLog(db.Model):
    __tablename__ = 'alert_logs'

    id              = db.Column(db.Integer, primary_key=True)
    alert_id        = db.Column(db.Integer, db.ForeignKey('alerts.id'))
    server_id       = db.Column(db.Integer, db.ForeignKey('servers.id'))
    triggered_value = db.Column(db.Float)
    triggered_at    = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at     = db.Column(db.DateTime, nullable=True)


class Command(db.Model):
    __tablename__ = 'commands'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    script      = db.Column(db.Text, nullable=False)
    category    = db.Column(db.String(50), default='maintenance')
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    logs = db.relationship('CommandLog', backref='command', lazy='dynamic',
                           cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Command {self.name}>'


class CommandLog(db.Model):
    __tablename__ = 'command_logs'

    id          = db.Column(db.Integer, primary_key=True)
    command_id  = db.Column(db.Integer, db.ForeignKey('commands.id'))
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'))
    server_id   = db.Column(db.Integer, db.ForeignKey('servers.id'), nullable=True)
    status      = db.Column(db.String(20), default='success')
    output      = db.Column(db.Text)
    executed_at = db.Column(db.DateTime, default=datetime.utcnow)
