from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import current_user, login_required
from models import db, Item, Feedback, User
from sqlalchemy import desc, func
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page with overview and recent items"""
    if not current_user.is_authenticated:
        # Show landing page for non-logged in users
        return render_template('landing.html')
    
    # Get recent items (added in the last 30 days)
    recent_date = datetime.now() - timedelta(days=30)
    recent_items = Item.query.filter(Item.created_at >= recent_date).order_by(Item.created_at.desc()).limit(6).all()
    
    # Get popular items (most liked/viewed)
    popular_items = db.session.query(
        Item,
        func.count(Feedback.id).label('interaction_count')
    ).join(Feedback).filter(
        Feedback.liked == True
    ).group_by(Item.id).order_by(desc('interaction_count')).limit(6).all()
    popular_items = [item for item, _ in popular_items]
    
    # Get user's recent activity
    user_activity = []
    if current_user.is_authenticated:
        user_activity = Feedback.query.filter_by(user_id=current_user.id).order_by(Feedback.updated_at.desc()).limit(5).all()
    
    # Get user's saved items
    saved_items = []
    if current_user.is_authenticated:
        saved_feedbacks = Feedback.query.filter_by(user_id=current_user.id, saved=True).order_by(Feedback.updated_at.desc()).limit(4).all()
        saved_items = [feedback.item for feedback in saved_feedbacks]
    
    # Get featured content (could be manually curated or algorithmically determined)
    featured_item = Item.query.filter_by(featured=True).order_by(func.random()).first()
    if not featured_item:
        # If no manually featured items, pick a random popular one
        featured_item = Item.query.order_by(func.random()).first()
    
    # Get user stats
    stats = {
        'viewed': 0,
        'liked': 0,
        'saved': 0,
        'streak': 0  # Number of consecutive days with activity
    }
    
    if current_user.is_authenticated:
        stats['viewed'] = Feedback.query.filter_by(user_id=current_user.id, viewed=True).count()
        stats['liked'] = Feedback.query.filter_by(user_id=current_user.id, liked=True).count()
        stats['saved'] = Feedback.query.filter_by(user_id=current_user.id, saved=True).count()
        
        # Calculate streak (consecutive days with activity)
        streak_days = 0
        current_date = datetime.now().date()
        
        while True:
            check_date = current_date - timedelta(days=streak_days)
            activity = Feedback.query.filter(
                Feedback.user_id == current_user.id,
                func.date(Feedback.updated_at) == check_date
            ).first()
            
            if activity:
                streak_days += 1
            else:
                break
                
        stats['streak'] = streak_days
    
    return render_template(
        'home.html',
        recent_items=recent_items,
        popular_items=popular_items,
        user_activity=user_activity,
        saved_items=saved_items,
        featured_item=featured_item,
        stats=stats
    )

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # Here you would typically send an email or store the contact message
        # For now, just flash a success message
        
        flash('Your message has been sent! We will get back to you soon.', 'success')
        return redirect(url_for('main.contact'))
        
    return render_template('contact.html')