from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from models import Item, db
from sqlalchemy import or_

search_bp = Blueprint('search', __name__)

@search_bp.route('/search')
@login_required
def search():
    """Search for items by title, description, or tags"""
    query = request.args.get('q', '')
    
    if not query:
        return render_template('search.html', items=[], query='')
    
    # Search in title, description, and tags
    search_results = Item.query.filter(
        or_(
            Item.title.ilike(f'%{query}%'),
            Item.description.ilike(f'%{query}%'),
            Item.tags.ilike(f'%{query}%'),
            Item.content.ilike(f'%{query}%')
        )
    ).all()
    
    # Mark items as liked/saved by the current user
    for item in search_results:
        item.is_liked = False
        item.is_saved = False
        feedback = db.session.query('Feedback').filter_by(user_id=current_user.id, item_id=item.id).first()
        if feedback:
            item.is_liked = feedback.liked
            item.is_saved = feedback.saved
    
    return render_template('search.html', items=search_results, query=query)