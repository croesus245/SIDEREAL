from app import app
from models import db
from models.gamification import Achievement
from datetime import datetime

# Sample achievements to initialize
sample_achievements = [
    {
        'name': 'First Steps',
        'description': 'View your first item',
        'badge_icon': 'fas fa-shoe-prints',
        'points': 5,
        'category': 'exploration',
        'requirement_type': 'view_count',
        'requirement_value': 1
    },
    {
        'name': 'Dedicated Explorer',
        'description': 'View 25 different items',
        'badge_icon': 'fas fa-compass',
        'points': 15,
        'category': 'exploration',
        'requirement_type': 'view_count',
        'requirement_value': 25
    },
    {
        'name': 'Content Connoisseur',
        'description': 'View 100 different items',
        'badge_icon': 'fas fa-glasses',
        'points': 50,
        'category': 'exploration',
        'requirement_type': 'view_count',
        'requirement_value': 100
    },
    {
        'name': 'First Like',
        'description': 'Like your first item',
        'badge_icon': 'fas fa-heart',
        'points': 5,
        'category': 'engagement',
        'requirement_type': 'like_count',
        'requirement_value': 1
    },
    {
        'name': 'Engagement Champion',
        'description': 'Like 20 different items',
        'badge_icon': 'fas fa-thumbs-up',
        'points': 20,
        'category': 'engagement',
        'requirement_type': 'like_count',
        'requirement_value': 20
    },
    {
        'name': 'Enthusiastic Supporter',
        'description': 'Like 50 different items',
        'badge_icon': 'fas fa-star',
        'points': 40,
        'category': 'engagement',
        'requirement_type': 'like_count',
        'requirement_value': 50
    },
    {
        'name': 'First Collection',
        'description': 'Save your first item',
        'badge_icon': 'fas fa-bookmark',
        'points': 5,
        'category': 'engagement',
        'requirement_type': 'save_count',
        'requirement_value': 1
    },
    {
        'name': 'Collection Master',
        'description': 'Save 25 different items',
        'badge_icon': 'fas fa-folder',
        'points': 25,
        'category': 'engagement',
        'requirement_type': 'save_count',
        'requirement_value': 25
    },
    {
        'name': 'Renaissance Person',
        'description': 'View items from 5 different categories',
        'badge_icon': 'fas fa-palette',
        'points': 30,
        'category': 'exploration',
        'requirement_type': 'category_diversity',
        'requirement_value': 5
    },
    {
        'name': 'Jack of All Trades',
        'description': 'View items from 10 different categories',
        'badge_icon': 'fas fa-tools',
        'points': 50,
        'category': 'exploration',
        'requirement_type': 'category_diversity',
        'requirement_value': 10
    }
]

def initialize_achievements():
    """Initialize the achievement database with sample achievements"""
    with app.app_context():
        # Check if achievements already exist
        existing_count = Achievement.query.count()
        if existing_count > 0:
            print(f"Achievements table already has {existing_count} records. Skipping initialization.")
            return
        
        # Add sample achievements
        for achievement_data in sample_achievements:
            achievement = Achievement(
                name=achievement_data['name'],
                description=achievement_data['description'],
                badge_icon=achievement_data['badge_icon'],
                points=achievement_data['points'],
                category=achievement_data['category'],
                requirement_type=achievement_data['requirement_type'],
                requirement_value=achievement_data['requirement_value'],
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(achievement)
        
        db.session.commit()
        print(f"Successfully initialized {len(sample_achievements)} achievements.")

if __name__ == '__main__':
    initialize_achievements()
