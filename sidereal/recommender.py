import numpy as np
from models import db, User, Item, Feedback
from collections import defaultdict
from flask_login import current_user
import random

class RecommendationEngine:
    """Engine for generating personalized recommendations"""
    
    def __init__(self):
        self.weight_role = 2.0  # Weight for role-based matching
        self.weight_interests = 1.5  # Weight for interest-based matching
        self.weight_user_history = 1.0  # Weight for user interaction history
        
    def get_recommendations(self, user_id, limit=10, exclude_viewed=True, category=None):
        """Generate personalized recommendations for a user"""
        user = db.session.get(User, user_id)
        if not user:
            return []
            
        # Get all items
        query = Item.query
        
        # Filter by category if provided
        if category:
            query = query.filter_by(category=category)
            
        all_items = query.all()
        
        # Get items the user has already interacted with
        user_feedbacks = Feedback.query.filter_by(user_id=user_id).all()
        viewed_item_ids = {feedback.item_id for feedback in user_feedbacks}
        
        # Filter out viewed items if requested
        if exclude_viewed:
            items_to_score = [item for item in all_items if item.id not in viewed_item_ids]
        else:
            items_to_score = all_items
            
        # If no items to score, return random items
        if not items_to_score:
            return random.sample(all_items, min(limit, len(all_items)))
            
        # Calculate scores for each item
        item_scores = []
        for item in items_to_score:
            score = self._calculate_item_score(user, item)
            item_scores.append((item, score))
            
        # Sort by score in descending order
        item_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Return top N recommendations
        top_items = [item for item, score in item_scores[:limit]]
        
        # Mark each item with whether it's liked/saved by the user
        for item in top_items:
            feedback = Feedback.query.filter_by(user_id=user_id, item_id=item.id).first()
            if feedback:
                item.is_liked = feedback.liked
                item.is_saved = feedback.saved
            else:
                item.is_liked = False
                item.is_saved = False
        
        return top_items
    
    def _calculate_item_score(self, user, item):
        """Calculate a relevance score for an item based on user attributes"""
        score = 0.0
        
        # Role-based matching
        if user.role and item.target_roles:
            # Check if user's role is in the item's target roles
            target_roles = [role.strip().lower() for role in item.target_roles.split(',')]
            if user.role.lower() in target_roles:
                score += self.weight_role
                
        # Interest-based matching
        if user.interests and item.tags:
            user_interests = [interest.strip().lower() for interest in user.interests.split(',')]
            item_tags = [tag.strip().lower() for tag in item.tags.split(',')]
            
            # Calculate overlap between interests and tags
            common_tags = set(user_interests).intersection(set(item_tags))
            if common_tags:
                score += self.weight_interests * (len(common_tags) / max(len(user_interests), 1))
                
        # Content similarity (could be expanded with more sophisticated measures)
        if item.category and user.preferred_categories:
            user_preferred_categories = [cat.strip().lower() for cat in user.preferred_categories.split(',')]
            if item.category.lower() in user_preferred_categories:
                score += 1.0
                
        # If the user has no preferences yet, give a baseline score
        if not user.role and not user.interests and not user.preferred_categories:
            # Give a small random score so recommendations aren't always the same
            score = random.uniform(0.1, 0.5)
                
        return score
    
    def update_user_preferences(self, user_id, item_id, liked=None, saved=None):
        """Update user preferences based on interactions"""
        user = db.session.get(User, user_id)
        item = db.session.get(Item, item_id)
        
        if not user or not item:
            return
            
        # This is a simplified version - in a real system, you might use 
        # machine learning to update user preferences based on their interactions
        
        # For now, we'll just add tags from liked items to the user's interests
        if liked:
            if item.tags and user.interests:
                # Extract existing interests
                user_interests = [i.strip() for i in user.interests.split(',')]
                
                # Extract tags from the item
                item_tags = [t.strip() for t in item.tags.split(',')]
                
                # Add new tags to interests if they're not already there
                for tag in item_tags:
                    if tag not in user_interests:
                        user_interests.append(tag)
                        
                # Update user interests
                user.interests = ', '.join(user_interests)
                db.session.commit()
                
        # If the user saves an item from a category they don't have in preferences, add it
        if saved:
            if item.category and user.preferred_categories:
                user_categories = [c.strip() for c in user.preferred_categories.split(',')]
                
                if item.category not in user_categories:
                    user_categories.append(item.category)
                    user.preferred_categories = ', '.join(user_categories)
                    db.session.commit()