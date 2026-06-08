from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db


class User(UserMixin, db.Model):
    __tablename__ = 'user'

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    role          = db.Column(db.String(20), default='user')
    bio           = db.Column(db.String(280))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    simulations = db.relationship(
        'Simulation', backref='author',
        lazy=True, cascade='all, delete-orphan'
    )

    @property
    def is_admin(self):
        return self.role == 'admin'

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)
