from app import app, db
from models import User, Item, Feedback
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

def seed_database():
    """Seed the database with test data"""
    with app.app_context():
        # Clear existing data
        Feedback.query.delete()
        Item.query.delete()
        User.query.delete()
        
        # Create test users
        users = [
            {
                'email': 'developer@example.com',
                'password': generate_password_hash('password'),
                'name': 'Test Developer',
                'role': 'Developer',
                'interests': 'Programming, Web Development, Python, JavaScript',
                'preferred_categories': 'Tutorials, Articles, Tools'
            },
            {
                'email': 'designer@example.com',
                'password': generate_password_hash('password'),
                'name': 'Test Designer',
                'role': 'Designer',
                'interests': 'UI/UX, Design Systems, Typography, Color Theory',
                'preferred_categories': 'Design Resources, Tutorials, Inspiration'
            },
            {
                'email': 'manager@example.com',
                'password': generate_password_hash('password'),
                'name': 'Test Manager',
                'role': 'Manager',
                'interests': 'Leadership, Project Management, Team Building, Productivity',
                'preferred_categories': 'Articles, Case Studies, Books'
            },
            {
                'email': 'admin@example.com',
                'password': generate_password_hash('password'),
                'name': 'Admin User',
                'role': 'Administrator',
                'is_admin': True,
                'interests': 'System Administration, Security, Data Analysis',
                'preferred_categories': 'Tools, Articles, Tutorials'
            }
        ]
        
        for user_data in users:
            user = User(**user_data)
            db.session.add(user)
        
        db.session.commit()
        
        # Create test items
        items = [
            # Developer-focused items
            {
                'title': 'Introduction to Python 3.10 Features',
                'description': 'Explore the new features in Python 3.10 including pattern matching, better error messages, and more.',
                'content': 'Detailed content about Python 3.10 features...',
                'url': 'https://example.com/python-3-10',
                'category': 'Tutorials',
                'tags': 'Python, Programming, Development',
                'target_roles': 'Developer, Data Scientist',
                'difficulty': 'Intermediate'
            },
            {
                'title': 'Building Modern Web Apps with React and TypeScript',
                'description': 'Learn how to leverage TypeScript with React to build type-safe, maintainable web applications.',
                'content': 'Detailed tutorial about React and TypeScript...',
                'url': 'https://example.com/react-typescript',
                'category': 'Tutorials',
                'tags': 'JavaScript, TypeScript, React, Web Development',
                'target_roles': 'Developer, Frontend Developer',
                'difficulty': 'Intermediate'
            },
            {
                'title': 'Introduction to Docker for Developers',
                'description': 'Get started with Docker containers and learn how they can streamline your development workflow.',
                'content': 'Introduction to Docker concepts and commands...',
                'url': 'https://example.com/docker-intro',
                'category': 'Tutorials',
                'tags': 'Docker, DevOps, Containers',
                'target_roles': 'Developer, DevOps Engineer',
                'difficulty': 'Beginner'
            },
            
            # Designer-focused items
            {
                'title': 'Color Theory for Digital Designers',
                'description': 'Understanding the principles of color theory and how to apply them in digital design projects.',
                'content': 'Detailed explanation of color theory concepts...',
                'url': 'https://example.com/color-theory',
                'category': 'Design Resources',
                'tags': 'Design, Color Theory, UI/UX',
                'target_roles': 'Designer, UI Designer',
                'difficulty': 'Beginner'
            },
            {
                'title': 'Creating Effective Design Systems',
                'description': 'Learn how to build and maintain design systems that scale for large applications.',
                'content': 'Guide to creating design systems...',
                'url': 'https://example.com/design-systems',
                'category': 'Design Resources',
                'tags': 'Design Systems, UI/UX, Design',
                'target_roles': 'Designer, UI Designer',
                'difficulty': 'Intermediate'
            },
            {
                'title': 'Typography Fundamentals for Web Design',
                'description': 'Master the basics of typography and learn how to choose and pair fonts for web projects.',
                'content': 'Comprehensive guide to typography in web design...',
                'url': 'https://example.com/typography',
                'category': 'Tutorials',
                'tags': 'Typography, Design, Web Design',
                'target_roles': 'Designer, UI Designer',
                'difficulty': 'Beginner'
            },
            
            # Manager-focused items
            {
                'title': 'Effective Remote Team Management',
                'description': 'Strategies and best practices for managing distributed teams and maintaining productivity.',
                'content': 'Guide to remote team management...',
                'url': 'https://example.com/remote-management',
                'category': 'Articles',
                'tags': 'Management, Leadership, Remote Work',
                'target_roles': 'Manager, Team Lead',
                'difficulty': 'Intermediate'
            },
            {
                'title': 'Agile Project Management Fundamentals',
                'description': 'Learn the core principles of Agile methodology and how to implement them in your team.',
                'content': 'Introduction to Agile project management...',
                'url': 'https://example.com/agile-basics',
                'category': 'Tutorials',
                'tags': 'Agile, Project Management, Scrum',
                'target_roles': 'Manager, Project Manager',
                'difficulty': 'Beginner'
            },
            {
                'title': 'Building High-Performance Teams',
                'description': 'Discover techniques for developing teams that collaborate effectively and deliver results.',
                'content': 'Guide to team building and performance...',
                'url': 'https://example.com/team-building',
                'category': 'Articles',
                'tags': 'Leadership, Team Building, Management',
                'target_roles': 'Manager, Team Lead',
                'difficulty': 'Intermediate'
            },
            
            # General interest items
            {
                'title': 'Introduction to Machine Learning',
                'description': 'A beginner-friendly guide to understanding machine learning concepts and applications.',
                'content': 'Introduction to machine learning basics...',
                'url': 'https://example.com/ml-intro',
                'category': 'Tutorials',
                'tags': 'Machine Learning, AI, Data Science',
                'target_roles': 'Developer, Data Scientist, Researcher',
                'difficulty': 'Beginner'
            },
            {
                'title': 'Productivity Tips for Remote Workers',
                'description': 'Practical strategies to stay productive and maintain work-life balance when working remotely.',
                'content': 'Collection of productivity tips...',
                'url': 'https://example.com/remote-productivity',
                'category': 'Articles',
                'tags': 'Productivity, Remote Work, Work-Life Balance',
                'target_roles': 'Developer, Designer, Manager',
                'difficulty': 'Beginner'
            },
            {
                'title': 'The Future of Web Technologies',
                'description': 'Explore emerging web technologies and how they will shape the future of the internet.',
                'content': 'Analysis of web technology trends...',
                'url': 'https://example.com/future-web',
                'category': 'Articles',
                'tags': 'Web Development, Technology, Future Trends',
                'target_roles': 'Developer, Designer, Product Manager',
                'difficulty': 'Intermediate'
            }
        ]
        
        for item_data in items:
            item = Item(**item_data)
            db.session.add(item)
        
        db.session.commit()
        
        # Create some feedback data to simulate user interactions
        users = User.query.all()
        items = Item.query.all()
        
        # For each user, create some feedback
        for user in users:
            # Get items most relevant to this user's role
            relevant_items = [item for item in items if user.role in item.target_roles]
            
            # Randomly like and save some items
            for item in random.sample(relevant_items, min(3, len(relevant_items))):
                feedback = Feedback(
                    user_id=user.id,
                    item_id=item.id,
                    liked=random.choice([True, False]),
                    saved=random.choice([True, False]),
                    viewed=True,
                    view_count=random.randint(1, 5),
                    created_at=datetime.now() - timedelta(days=random.randint(1, 30)),
                    updated_at=datetime.now()
                )
                db.session.add(feedback)
        
        db.session.commit()
        
        print("Database seeded successfully!")

if __name__ == "__main__":
    seed_database()