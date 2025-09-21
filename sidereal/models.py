from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(100), nullable=True)
    interests = db.Column(db.Text, nullable=True)  # Comma-separated list of interests
    preferred_categories = db.Column(db.Text, nullable=True)  # Add this line
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    feedbacks = db.relationship('Feedback', backref='user', lazy=True)

class Item(db.Model):
    __tablename__ = 'items'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    content = db.Column(db.Text, nullable=True)  # Add this field
    url = db.Column(db.String(500), nullable=True)  # Add this field
    category = db.Column(db.String(100), nullable=True)
    tags = db.Column(db.Text, nullable=True)  # Comma-separated tags
    target_roles = db.Column(db.Text, nullable=True)  # Add this field - comma-separated roles
    difficulty = db.Column(db.String(50), nullable=True)  # Add this field
    featured = db.Column(db.Boolean, default=False)  # Add this field to your Item model
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationship with feedback
    feedbacks = db.relationship('Feedback', backref='item', lazy=True)

class Feedback(db.Model):
    __tablename__ = 'feedback'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    liked = db.Column(db.Boolean, default=False)
    saved = db.Column(db.Boolean, default=False)
    viewed = db.Column(db.Boolean, default=True)
    view_count = db.Column(db.Integer, default=1)
    rating = db.Column(db.Integer, nullable=True)  # Optional 1-5 rating
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)