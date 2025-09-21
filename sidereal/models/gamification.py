from datetime import datetime
from models import db, User

class Achievement(db.Model):
    __tablename__ = 'achievements'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    badge_icon = db.Column(db.String(100), nullable=False)  # CSS class or image filename
    points = db.Column(db.Integer, default=10)
    category = db.Column(db.String(50), nullable=False)  # e.g., 'exploration', 'engagement', 'feedback'
    requirement_type = db.Column(db.String(50), nullable=False)  # e.g., 'view_count', 'like_count', 'category_diversity'
    requirement_value = db.Column(db.Integer, default=1)  # Number required to earn achievement
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationships
    user_achievements = db.relationship('UserAchievement', backref='achievement', lazy=True, cascade="all, delete-orphan")

class UserAchievement(db.Model):
    __tablename__ = 'user_achievements'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    achievement_id = db.Column(db.Integer, db.ForeignKey('achievements.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.now)
    
    # Unique constraint to ensure a user can earn an achievement only once
    __table_args__ = (db.UniqueConstraint('user_id', 'achievement_id', name='user_achievement_uc'),)
    
class UserPoints(db.Model):
    __tablename__ = 'user_points'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    total_points = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationship with user
    user = db.relationship('User', backref=db.backref('points_info', uselist=False))
    
    @classmethod
    def get_or_create(cls, db_session, user_id):
        """Get existing points record or create a new one if it doesn't exist"""
        points_record = cls.query.filter_by(user_id=user_id).first()
        if not points_record:
            points_record = cls(user_id=user_id)
            db_session.add(points_record)
            db_session.commit()
        return points_record
