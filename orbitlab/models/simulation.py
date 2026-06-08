from datetime import datetime
from ..extensions import db


class Simulation(db.Model):
    __tablename__ = 'simulation'

    id             = db.Column(db.Integer, primary_key=True)
    title          = db.Column(db.String(120), nullable=False)
    description    = db.Column(db.Text)
    scenario       = db.Column(db.String(40), default='custom')
    config_json    = db.Column(db.Text, nullable=False)
    is_public      = db.Column(db.Boolean, default=True)
    fork_count     = db.Column(db.Integer, default=0)
    source_demo_id = db.Column(db.Integer, db.ForeignKey('demo.id'), nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    user_id        = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
