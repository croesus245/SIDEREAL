from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, User, Item, Feedback
from sqlalchemy import func, desc
from datetime import datetime, timedelta
import json

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Admin access decorator
def admin_required(f):
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin_bp.route('/')
@admin_required
def admin_dashboard():
    """Admin dashboard with overview statistics"""
    # Count statistics
    user_count = User.query.count()
    item_count = Item.query.count()
    feedback_count = Feedback.query.count()
    
    # New users in the last 7 days
    last_week = datetime.now() - timedelta(days=7)
    new_users_count = User.query.filter(User.created_at >= last_week).count()
    
    # Most viewed items
    most_viewed_items = db.session.query(
        Item,
        func.count(Feedback.id).label('view_count')
    ).join(Feedback).filter(
        Feedback.viewed == True
    ).group_by(Item.id).order_by(desc('view_count')).limit(5).all()
    
    # Most active users
    most_active_users = db.session.query(
        User,
        func.count(Feedback.id).label('activity_count')
    ).join(Feedback).group_by(User.id).order_by(desc('activity_count')).limit(5).all()
    
    # Categories distribution
    categories = db.session.query(
        Item.category,
        func.count(Item.id).label('count')
    ).group_by(Item.category).order_by(desc('count')).all()
    
    category_data = {
        'labels': [c[0] for c in categories],
        'values': [c[1] for c in categories]
    }
    
    # User role distribution
    roles = db.session.query(
        User.role,
        func.count(User.id).label('count')
    ).filter(User.role.isnot(None)).group_by(User.role).order_by(desc('count')).all()
    
    role_data = {
        'labels': [r[0] for r in roles],
        'values': [r[1] for r in roles]
    }
    
    return render_template('admin/dashboard.html',
                          user_count=user_count,
                          item_count=item_count,
                          feedback_count=feedback_count,
                          new_users_count=new_users_count,
                          most_viewed_items=most_viewed_items,
                          most_active_users=most_active_users,
                          category_data=json.dumps(category_data),
                          role_data=json.dumps(role_data))

@admin_bp.route('/users')
@admin_required
def manage_users():
    """Manage users"""
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/<int:user_id>')
@admin_required
def user_detail(user_id):
    """User detail view"""
    user = db.session.get(User, user_id)
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('admin.manage_users'))
    
    # Get user's feedback activity
    user_feedbacks = Feedback.query.filter_by(user_id=user_id).order_by(Feedback.updated_at.desc()).all()
    
    # Get user's most viewed categories
    user_categories = db.session.query(
        Item.category,
        func.count(Feedback.id).label('view_count')
    ).join(Feedback).filter(
        Feedback.user_id == user_id,
        Feedback.viewed == True
    ).group_by(Item.category).order_by(desc('view_count')).limit(5).all()
    
    return render_template('admin/user_detail.html', 
                          user=user, 
                          feedbacks=user_feedbacks,
                          categories=user_categories)

@admin_bp.route('/users/<int:user_id>/toggle_admin', methods=['POST'])
@admin_required
def toggle_admin(user_id):
    """Toggle admin status"""
    user = db.session.get(User, user_id)
    if not user:
        flash('User not found', 'error')
        return redirect(url_for('admin.manage_users'))
    
    # Don't allow removing admin from yourself
    if user.id == current_user.id:
        flash('You cannot remove your own admin privileges', 'error')
        return redirect(url_for('admin.user_detail', user_id=user_id))
    
    user.is_admin = not user.is_admin
    db.session.commit()
    
    flash(f'Admin status for {user.name} has been {"granted" if user.is_admin else "revoked"}', 'success')
    return redirect(url_for('admin.user_detail', user_id=user_id))

@admin_bp.route('/items')
@admin_required
def manage_items():
    """Manage items"""
    items = Item.query.order_by(Item.created_at.desc()).all()
    return render_template('admin/items.html', items=items)

@admin_bp.route('/items/new', methods=['GET', 'POST'])
@admin_required
def new_item():
    """Create a new item"""
    if request.method == 'POST':
        # Create new item
        item = Item(
            title=request.form.get('title'),
            description=request.form.get('description'),
            content=request.form.get('content'),
            url=request.form.get('url'),
            category=request.form.get('category'),
            tags=request.form.get('tags'),
            target_roles=request.form.get('target_roles'),
            difficulty=request.form.get('difficulty'),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(item)
        db.session.commit()
        
        flash('Item created successfully', 'success')
        return redirect(url_for('admin.manage_items'))
    
    # Get categories and roles for dropdowns
    categories = db.session.query(Item.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    roles = db.session.query(User.role).distinct().all()
    roles = [r[0] for r in roles if r[0]]
    
    return render_template('admin/item_form.html', 
                          item=None, 
                          categories=categories,
                          roles=roles,
                          action='Create')

@admin_bp.route('/items/<int:item_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_item(item_id):
    """Edit an existing item"""
    item = db.session.get(Item, item_id)
    if not item:
        flash('Item not found', 'error')
        return redirect(url_for('admin.manage_items'))
    
    if request.method == 'POST':
        # Update item
        item.title = request.form.get('title')
        item.description = request.form.get('description')
        item.content = request.form.get('content')
        item.url = request.form.get('url')
        item.category = request.form.get('category')
        item.tags = request.form.get('tags')
        item.target_roles = request.form.get('target_roles')
        item.difficulty = request.form.get('difficulty')
        item.updated_at = datetime.now()
        
        db.session.commit()
        
        flash('Item updated successfully', 'success')
        return redirect(url_for('admin.manage_items'))
    
    # Get categories and roles for dropdowns
    categories = db.session.query(Item.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    roles = db.session.query(User.role).distinct().all()
    roles = [r[0] for r in roles if r[0]]
    
    return render_template('admin/item_form.html', 
                          item=item, 
                          categories=categories,
                          roles=roles,
                          action='Update')

@admin_bp.route('/items/<int:item_id>/delete', methods=['POST'])
@admin_required
def delete_item(item_id):
    """Delete an item"""
    item = db.session.get(Item, item_id)
    if not item:
        flash('Item not found', 'error')
        return redirect(url_for('admin.manage_items'))
    
    # Delete associated feedback first to avoid foreign key constraints
    Feedback.query.filter_by(item_id=item_id).delete()
    
    db.session.delete(item)
    db.session.commit()
    
    flash('Item deleted successfully', 'success')
    return redirect(url_for('admin.manage_items'))

@admin_bp.route('/analytics')
@admin_required
def analytics():
    """View analytics"""
    # Time periods for charts
    now = datetime.now()
    periods = {
        'day': now - timedelta(days=1),
        'week': now - timedelta(weeks=1),
        'month': now - timedelta(days=30),
        'year': now - timedelta(days=365)
    }
    
    # Get selected time period
    period = request.args.get('period', 'month')
    start_date = periods.get(period, periods['month'])
    
    # User registrations over time
    user_signups = db.session.query(
        func.date(User.created_at).label('date'),
        func.count(User.id).label('count')
    ).filter(
        User.created_at >= start_date
    ).group_by('date').order_by('date').all()
    
    signup_data = {
        'labels': [str(entry[0]) for entry in user_signups],
        'values': [entry[1] for entry in user_signups]
    }
    
    # Item views over time
    item_views = db.session.query(
        func.date(Feedback.created_at).label('date'),
        func.count(Feedback.id).label('count')
    ).filter(
        Feedback.viewed == True,
        Feedback.created_at >= start_date
    ).group_by('date').order_by('date').all()
    
    views_data = {
        'labels': [str(entry[0]) for entry in item_views],
        'values': [entry[1] for entry in item_views]
    }
    
    # Most liked items
    most_liked_items = db.session.query(
        Item,
        func.count(Feedback.id).label('like_count')
    ).join(Feedback).filter(
        Feedback.liked == True
    ).group_by(Item.id).order_by(desc('like_count')).limit(10).all()
    
    # Most saved items
    most_saved_items = db.session.query(
        Item,
        func.count(Feedback.id).label('save_count')
    ).join(Feedback).filter(
        Feedback.saved == True
    ).group_by(Item.id).order_by(desc('save_count')).limit(10).all()
    
    return render_template('admin/analytics.html',
                          period=period,
                          signup_data=json.dumps(signup_data),
                          views_data=json.dumps(views_data),
                          most_liked_items=most_liked_items,
                          most_saved_items=most_saved_items)