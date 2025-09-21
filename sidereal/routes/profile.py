from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Feedback, Item

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
@login_required
def view_profile():
    # Get saved items (items the user has marked as saved)
    saved_feedbacks = Feedback.query.filter_by(user_id=current_user.id, saved=True).all()
    saved_items = [feedback.item for feedback in saved_feedbacks]
    
    # Get liked items (items the user has liked)
    liked_feedbacks = Feedback.query.filter_by(user_id=current_user.id, liked=True).all()
    liked_items = [feedback.item for feedback in liked_feedbacks]
    
    # Get recent activity (combine liked and saved actions)
    recent_feedbacks = Feedback.query.filter_by(user_id=current_user.id).order_by(Feedback.created_at.desc()).limit(5).all()
    
    # Convert to activity format
    recent_activity = []
    for feedback in recent_feedbacks:
        if feedback.liked:
            recent_activity.append({
                'type': 'like',
                'item': feedback.item,
                'timestamp': feedback.created_at
            })
        if feedback.saved:
            recent_activity.append({
                'type': 'save',
                'item': feedback.item,
                'timestamp': feedback.created_at
            })
    
    # Sort by timestamp (most recent first)
    recent_activity.sort(key=lambda x: x['timestamp'], reverse=True)
    
    return render_template('profile/view.html',
                          saved_items=saved_items,
                          liked_items=liked_items,
                          recent_activity=recent_activity[:5])  # Limit to 5 most recent activities

@profile_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        role = request.form.get('role')
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # Basic validation
        if not name or not email or not role:
            flash('Please fill in all required fields')
            return redirect(url_for('profile.edit_profile'))
            
        # Check if email already exists for another user
        existing_user = User.query.filter(User.email == email, User.id != current_user.id).first()
        if existing_user:
            flash('Email already in use by another account')
            return redirect(url_for('profile.edit_profile'))
            
        # Update basic info
        current_user.name = name
        current_user.email = email
        current_user.role = role
        
        # Update password if provided
        if new_password:
            if not current_password:
                flash('Current password is required to set a new password')
                return redirect(url_for('profile.edit_profile'))
                
            if not check_password_hash(current_user.password, current_password):
                flash('Current password is incorrect')
                return redirect(url_for('profile.edit_profile'))
                
            if new_password != confirm_password:
                flash('New passwords do not match')
                return redirect(url_for('profile.edit_profile'))
                
            current_user.password = generate_password_hash(new_password)
            
        db.session.commit()
        flash('Profile updated successfully')
        return redirect(url_for('profile.view_profile'))
        
    return render_template('profile/edit.html', user=current_user)

@profile_bp.route('/profile/interests', methods=['GET', 'POST'])
@login_required
def edit_interests():
    """Edit user interests"""
    # Get all available tags
    all_items = Item.query.all()
    all_tags = set()
    
    for item in all_items:
        tags = item.tags.split(',')
        for tag in tags:
            all_tags.add(tag.strip())
    
    if request.method == 'POST':
        # Get selected interests
        selected_interests = request.form.getlist('interests')
        
        # Update user interests
        current_user.interests = ','.join(selected_interests)
        db.session.commit()
        
        flash('Interests updated successfully')
        return redirect(url_for('profile.view_profile'))
    
    # Get user's current interests
    user_interests = current_user.interests.split(',') if current_user.interests else []
    
    return render_template('profile/interests.html', 
                          all_tags=sorted(all_tags), 
                          user_interests=user_interests)

@profile_bp.route('/profile/saved-items')
@login_required
def saved_items():
    """View all saved items"""
    # Get saved items (items the user has marked as saved)
    saved_feedbacks = Feedback.query.filter_by(user_id=current_user.id, saved=True).all()
    saved_items = [feedback.item for feedback in saved_feedbacks]
    
    return render_template('profile/saved_items.html', items=saved_items)

@profile_bp.route('/profile/saved-items/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_saved_item(item_id):
    """Remove an item from saved items"""
    feedback = Feedback.query.filter_by(user_id=current_user.id, item_id=item_id).first()
    
    if feedback:
        feedback.saved = False
        db.session.commit()
        flash('Item removed from saved items', 'success')
    
    return redirect(url_for('profile.saved_items'))

@profile_bp.route('/preferences', methods=['GET', 'POST'])
@login_required
def edit_preferences():
    """Edit user preferences for better recommendations"""
    # Get all available categories 
    categories = db.session.query(Item.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    # Define common roles
    roles = [
        "Developer", "Designer", "Product Manager", "Data Scientist",
        "Manager", "Marketer", "Entrepreneur", "Student", "Researcher",
        "Content Creator", "Other"
    ]
    
    if request.method == 'POST':
        # Update user preferences
        current_user.role = request.form.get('role')
        current_user.interests = ','.join(request.form.getlist('interests'))
        current_user.preferred_categories = ','.join(request.form.getlist('categories'))
        
        db.session.commit()
        flash('Your preferences have been updated!', 'success')
        return redirect(url_for('recommender.recommendations'))
    
    # Parse existing preferences
    selected_categories = []
    if current_user.preferred_categories:
        selected_categories = [c.strip() for c in current_user.preferred_categories.split(',')]
    
    selected_interests = []
    if current_user.interests:
        selected_interests = [i.strip() for i in current_user.interests.split(',')]
    
    return render_template('profile/preferences.html',
                          categories=categories,
                          selected_categories=selected_categories,
                          roles=roles,
                          selected_interests=selected_interests)