from datetime import datetime
from ..extensions import db


class Demo(db.Model):
    __tablename__ = 'demo'

    id              = db.Column(db.Integer, primary_key=True)
    # Slug key e.g. "figure_eight" — unique, used in URLs and API
    key             = db.Column(db.String(60), unique=True, nullable=False)
    title           = db.Column(db.String(120), nullable=False)
    description     = db.Column(db.Text)
    # '2body' | '3body' | 'nbody' | 'custom'
    scenario        = db.Column(db.String(20))
    # 'beginner' | 'intermediate' | 'advanced'
    difficulty      = db.Column(db.String(20))
    # JSON list of concept keys e.g. ["keplers_laws", "two_body"]
    concepts        = db.Column(db.Text, default='[]')
    # JSON list of learning point strings
    learning_points = db.Column(db.Text, default='[]')
    # Physics payload: {"G": ..., "softening": ..., "bodies": [...]}
    config_json     = db.Column(db.Text, nullable=False)
    is_published    = db.Column(db.Boolean, default=True)
    sort_order      = db.Column(db.Integer, default=0)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at      = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
