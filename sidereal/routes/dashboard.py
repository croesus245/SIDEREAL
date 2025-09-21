from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import db, Item, Feedback
from sqlalchemy import func, desc
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    """Display user dashboard with activity stats and insights"""
    # Get counts of different activities
    viewed_count = Feedback.query.filter_by(user_id=current_user.id, viewed=True).count()
    liked_count = Feedback.query.filter_by(user_id=current_user.id, liked=True).count()
    saved_count = Feedback.query.filter_by(user_id=current_user.id, saved=True).count()
    
    # Get recent activity
    recent_feedbacks = Feedback.query.filter_by(user_id=current_user.id) \
                              .order_by(Feedback.updated_at.desc()) \
                              .limit(5) \
                              .all()
    
    # Get saved items for the dashboard
    saved_feedbacks = Feedback.query.filter_by(user_id=current_user.id, saved=True) \
                             .order_by(Feedback.updated_at.desc()) \
                             .limit(3) \
                             .all()
    saved_items = [feedback.item for feedback in saved_feedbacks]
    
    # Get top category
    top_category_result = db.session.query(
        Item.category, 
        func.count(Item.id).label('count')
    ).join(Feedback).filter(
        Feedback.user_id == current_user.id,
        Feedback.viewed == True
    ).group_by(Item.category).order_by(desc('count')).first()
    
    top_category = top_category_result[0] if top_category_result else None
    
    # Calculate days since joined
    days_since_joined = (datetime.now() - current_user.created_at).days + 1
    
    return render_template('dashboard.html',
                          viewed_count=viewed_count,
                          liked_count=liked_count,
                          saved_count=saved_count,
                          recent_feedbacks=recent_feedbacks,
                          saved_items=saved_items,
                          top_category=top_category,
                          days_since_joined=days_since_joined)