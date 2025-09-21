from flask import Blueprint, render_template, request, jsonify, current_app, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, Item, Feedback, User
from recommender import RecommendationEngine
from datetime import datetime
from sqlalchemy import func, desc

recommender_bp = Blueprint('recommender', __name__)

# Initialize recommendation engine
recommendation_engine = RecommendationEngine()

@recommender_bp.route('/recommendations')
@login_required
def recommendations():
    """Display personalized recommendations to the user"""
    # Get filter parameters
    category = request.args.get('category')
    difficulty = request.args.get('difficulty')
    sort = request.args.get('sort', 'recommended')  # Options: recommended, newest, popular
    
    # Get recommended items
    if sort == 'recommended':
        # Use recommendation engine
        recommended_items = recommendation_engine.get_recommendations(
            user_id=current_user.id,
            limit=20,
            exclude_viewed=not request.args.get('show_viewed', False),
            category=category,
            difficulty=difficulty
        )
    elif sort == 'newest':
        # Get newest items with filters
        query = Item.query.order_by(Item.created_at.desc())
        if category: 
            query = query.filter_by(category=category)
        if difficulty:
            query = query.filter_by(difficulty=difficulty)
        recommended_items = query.limit(20).all()
    elif sort == 'popular':
        # Get most popular items based on likes/views
        recommended_items = db.session.query(
            Item,
            func.count(Feedback.id).label('interaction_count')
        ).join(Feedback).filter(
            Feedback.liked == True
        )
        if category:
            recommended_items = recommended_items.filter(Item.category == category)
        if difficulty:
            recommended_items = recommended_items.filter(Item.difficulty == difficulty)
        
        recommended_items = recommended_items.group_by(Item.id).order_by(desc('interaction_count')).limit(20).all()
        recommended_items = [item for item, _ in recommended_items]
    
    # Mark items as liked/saved
    for item in recommended_items:
        feedback = Feedback.query.filter_by(user_id=current_user.id, item_id=item.id).first()
        if feedback:
            item.is_liked = feedback.liked
            item.is_saved = feedback.saved
        else:
            item.is_liked = False
            item.is_saved = False
    
    # Get categories and difficulties for filtering
    categories = db.session.query(Item.category).distinct().all()
    categories = [c[0] for c in categories if c[0]]
    
    difficulties = db.session.query(Item.difficulty).distinct().all()
    difficulties = [d[0] for d in difficulties if d[0]]
    
    return render_template('recommendations.html',
                           items=recommended_items,
                           categories=categories,
                           difficulties=difficulties,
                           selected_category=category,
                           selected_difficulty=difficulty,
                           selected_sort=sort)

@recommender_bp.route('/api/like/<int:item_id>', methods=['POST'])
@login_required
def like_item(item_id):
    """API endpoint to like/unlike an item"""
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({'success': False, 'error': 'Item not found'}), 404
    
    # Check if feedback already exists
    feedback = Feedback.query.filter_by(user_id=current_user.id, item_id=item_id).first()
    
    if feedback:
        # Toggle like status
        feedback.liked = not feedback.liked
        feedback.updated_at = datetime.now()
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            item_id=item_id,
            liked=True,
            viewed=True,
            view_count=1,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(feedback)
    
    db.session.commit()
    
    # Update user preferences based on this interaction
    recommendation_engine.update_user_preferences(
        user_id=current_user.id,
        item_id=item_id,
        liked=feedback.liked
    )
    
    return jsonify({
        'success': True,
        'liked': feedback.liked
    })

@recommender_bp.route('/api/save/<int:item_id>', methods=['POST'])
@login_required
def save_item(item_id):
    """API endpoint to save/unsave an item"""
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({'success': False, 'error': 'Item not found'}), 404
    
    # Check if feedback already exists
    feedback = Feedback.query.filter_by(user_id=current_user.id, item_id=item_id).first()
    
    if feedback:
        # Toggle saved status
        feedback.saved = not feedback.saved
        feedback.updated_at = datetime.now()
    else:
        # Create new feedback
        feedback = Feedback(
            user_id=current_user.id,
            item_id=item_id,
            saved=True,
            viewed=True,
            view_count=1,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        db.session.add(feedback)
    
    db.session.commit()
    
    # Update user preferences based on this interaction
    recommendation_engine.update_user_preferences(
        user_id=current_user.id,
        item_id=item_id,
        saved=feedback.saved
    )
    
    return jsonify({
        'success': True,
        'saved': feedback.saved
    })

@recommender_bp.route('/api/view/<int:item_id>', methods=['POST'])
@login_required
def record_view(item_id):
    """API endpoint to record that an item was viewed"""
    item = db.session.get(Item, item_id)
    if not item:
        return jsonify({'success': False, 'error': 'Item not found'}), 404
    
    # Check if feedback already exists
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
    
    return jsonify({
        'success': True,
        'views': feedback.view_count
    })