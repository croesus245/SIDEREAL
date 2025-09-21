from models import User, Item, Feedback
from sqlalchemy import func
from collections import defaultdict

class RecommenderEngine:
    def __init__(self, db):
        self.db = db
        
    def get_recommendations_for_user(self, user_id, limit=10):
        """Get recommendations using a hybrid approach"""
        # Get role-based recommendations
        role_based = self.get_role_based_recommendations(user_id, limit=5)
        
        # Get collaborative filtering recommendations
        collaborative = self.get_collaborative_recommendations(user_id, limit=5)
        
        # Get content-based recommendations
        content_based = self.get_content_based_recommendations(user_id, limit=5)
        
        # Combine recommendations (removing duplicates)
        all_items = {}
        for item in role_based + collaborative + content_based:
            if item.id not in all_items:
                all_items[item.id] = item
                
        return list(all_items.values())[:limit]
    
    def get_role_based_recommendations(self, user_id, limit=5):
        """Get recommendations based on user role"""
        user = User.query.get(user_id)
        if not user:
            return []
            
        # Get user's feedback to exclude items they've already interacted with
        feedback = Feedback.query.filter_by(user_id=user_id).all()
        seen_item_ids = [f.item_id for f in feedback]
        
        # Get items for the user's role that they haven't seen yet
        if seen_item_ids:
            role_items = Item.query.filter_by(category=user.role)\
                                .filter(Item.id.notin_(seen_item_ids))\
                                .limit(limit).all()
        else:
            role_items = Item.query.filter_by(category=user.role)\
                                .limit(limit).all()
        
        return role_items
        
    def get_collaborative_recommendations(self, user_id, limit=5):
        """Get recommendations based on similar users' preferences"""
        # Get the current user's liked items
        user_likes = Feedback.query.filter_by(user_id=user_id, liked=True).all()
        user_liked_item_ids = [f.item_id for f in user_likes]
        
        # If user hasn't liked anything yet, return empty list
        if not user_liked_item_ids:
            return []
            
        # Find users who liked similar items
        similar_users = Feedback.query.filter(
            Feedback.item_id.in_(user_liked_item_ids),
            Feedback.user_id != user_id,
            Feedback.liked == True
        ).with_entities(Feedback.user_id).distinct().all()
        
        similar_user_ids = [u[0] for u in similar_users]
        
        # If no similar users found, return empty list
        if not similar_user_ids:
            return []
            
        # Get items liked by similar users that current user hasn't seen
        user_seen_items = Feedback.query.filter_by(user_id=user_id).with_entities(Feedback.item_id).all()
        user_seen_item_ids = [i[0] for i in user_seen_items]
        
        if user_seen_item_ids:
            similar_user_likes = Feedback.query.filter(
                Feedback.user_id.in_(similar_user_ids),
                Feedback.liked == True,
                ~Feedback.item_id.in_(user_seen_item_ids)
            ).with_entities(Feedback.item_id, func.count(Feedback.id).label('popularity'))\
             .group_by(Feedback.item_id)\
             .order_by(func.count(Feedback.id).desc())\
             .limit(limit).all()
        else:
            similar_user_likes = Feedback.query.filter(
                Feedback.user_id.in_(similar_user_ids),
                Feedback.liked == True
            ).with_entities(Feedback.item_id, func.count(Feedback.id).label('popularity'))\
             .group_by(Feedback.item_id)\
             .order_by(func.count(Feedback.id).desc())\
             .limit(limit).all()
        
        item_ids = [i[0] for i in similar_user_likes]
        
        if not item_ids:
            return []
            
        items = Item.query.filter(Item.id.in_(item_ids)).all()
        
        # Sort items based on popularity
        popularity_dict = {i[0]: i[1] for i in similar_user_likes}
        items.sort(key=lambda x: popularity_dict.get(x.id, 0), reverse=True)
        
        return items
        
    def get_content_based_recommendations(self, user_id, limit=5):
        """Get recommendations based on content similarity to liked items"""
        # Get the current user's liked items
        user_likes = Feedback.query.filter_by(user_id=user_id, liked=True).all()
        
        # If user hasn't liked anything yet, return empty list
        if not user_likes:
            return []
            
        # Get the full liked items
        liked_items = Item.query.filter(Item.id.in_([f.item_id for f in user_likes])).all()
        
        # Get all items
        all_items = Item.query.all()
        
        # Get items the user has already seen
        user_seen = Feedback.query.filter_by(user_id=user_id).with_entities(Feedback.item_id).all()
        user_seen_ids = [i[0] for i in user_seen]
        
        # Calculate similarity based on tags
        item_scores = defaultdict(float)
        
        for liked_item in liked_items:
            liked_tags = set(liked_item.tags.split(',') if liked_item.tags else [])
            
            for item in all_items:
                # Skip if user has already seen this item
                if item.id in user_seen_ids or item.id in [i.id for i in liked_items]:
                    continue
                    
                # Calculate similarity based on common tags
                item_tags = set(item.tags.split(',') if item.tags else [])
                
                # Jaccard similarity: size of intersection / size of union
                if liked_tags and item_tags:
                    intersection = len(liked_tags.intersection(item_tags))
                    union = len(liked_tags.union(item_tags))
                    similarity = intersection / union if union > 0 else 0
                    item_scores[item.id] += similarity
        
        # Sort items by similarity score
        sorted_items = sorted(item_scores.items(), key=lambda x: x[1], reverse=True)
        top_item_ids = [i[0] for i in sorted_items[:limit]]
        
        # Get the actual items
        if not top_item_ids:
            return []
            
        recommended_items = Item.query.filter(Item.id.in_(top_item_ids)).all()
        
        # Sort items based on calculated scores
        score_dict = {i[0]: i[1] for i in sorted_items}
        recommended_items.sort(key=lambda x: score_dict.get(x.id, 0), reverse=True)
        
        return recommended_items