from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Item, Feedback
from datetime import datetime

item_bp = Blueprint('item', __name__, url_prefix='/item')

@item_bp.route('/<int:item_id>')
@login_required
def item_detail(item_id):
    """Display detailed view of an item"""
    item = db.session.get(Item, item_id)
    if not item:
        flash('Item not found', 'error')
        return redirect(url_for('recommender.recommendations'))
    
    # Record that the user viewed this item
    feedback = Feedback.query.filter_by(user_id=current_user.id, item_id=item_id).first()
    
    if feedback:
        # Update view count
        feedback.viewed = True
        feedback.view_count += 1
        feedback.updated_at = datetime.now()
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            item_id=item_id,
            viewed=True,
            view_count=1,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(feedback)
    
    db.session.commit()
    
    # Get related items (items with similar tags)
    related_items = []
    if item.tags:
        item_tags = [tag.strip().lower() for tag in item.tags.split(',')]
        
        # Query for items with similar tags
        all_items = Item.query.filter(Item.id != item_id).all()
        item_scores = []
        
        for other_item in all_items:
            if other_item.tags:
                other_tags = [tag.strip().lower() for tag in other_item.tags.split(',')]
                
                # Calculate tag overlap
                common_tags = set(item_tags).intersection(set(other_tags))
                if common_tags:
                    score = len(common_tags) / max(len(item_tags), len(other_tags))
                    item_scores.append((other_item, score))
        
        # Sort by score and get top 3
        item_scores.sort(key=lambda x: x[1], reverse=True)
        related_items = [item for item, score in item_scores[:3]]
    
    return render_template('item/detail.html', 
                           item=item, 
                           feedback=feedback,
                           related_items=related_items)

@item_bp.route('/<int:item_id>/like', methods=['POST'])
@login_required
def toggle_like(item_id):
    """Toggle like status for an item"""
    item = Item.query.get_or_404(item_id)
    
    # Get the request data
    data = request.get_json()
    liked = data.get('liked', False)
    
    # Check if user already has feedback for this item
    feedback = Feedback.query.filter_by(
        user_id=current_user.id,
        item_id=item_id
    ).first()
    
    if feedback:
        # Update existing feedback
        feedback.liked = liked
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            item_id=item_id,
            liked=liked,
            saved=False
        )
        db.session.add(feedback)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'liked': liked
    })

@item_bp.route('/<int:item_id>/save', methods=['POST'])
@login_required
def toggle_save(item_id):
    """Toggle save status for an item"""
    item = Item.query.get_or_404(item_id)
    
    # Get the request data
    data = request.get_json()
    saved = data.get('saved', False)
    
    # Check if user already has feedback for this item
    feedback = Feedback.query.filter_by(
        user_id=current_user.id,
        item_id=item_id
    ).first()
    
    if feedback:
        # Update existing feedback
        feedback.saved = saved
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            item_id=item_id,
            liked=False,
            saved=saved
        )
        db.session.add(feedback)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'saved': saved
    })

@item_bp.route('/<int:item_id>/feedback', methods=['POST'])
@login_required
def submit_feedback(item_id):
    """Submit general feedback about an item's relevance"""
    # Get the request data
    data = request.get_json()
    feedback_type = data.get('type')
    
    # Here you would typically store this feedback data
    # For now, we'll just return success
    
    return jsonify({
        'success': True,
        'message': 'Feedback recorded'
    })