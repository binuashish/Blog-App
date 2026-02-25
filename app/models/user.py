from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password      = db.Column(db.String(200), nullable=False)
    bio           = db.Column(db.Text, default='')
    # Roles: admin | author | reader
    role          = db.Column(db.String(20), nullable=False, default='reader')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    posts         = db.relationship('Post', backref='author', lazy=True, cascade='all, delete-orphan')
    comments      = db.relationship('Comment', backref='commenter', lazy=True, cascade='all, delete-orphan')
    likes         = db.relationship('Like', backref='user', lazy=True, cascade='all, delete-orphan')
