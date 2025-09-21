from app import app, db
from models import User, Item, Feedback
from werkzeug.security import generate_password_hash

def add_sample_data():
    with app.app_context():
        # Clear existing data
        Feedback.query.delete()
        Item.query.delete()
        User.query.delete()
        
        # Add sample users
        users = [
            User(name="Student User", email="student@example.com", 
                 password=generate_password_hash("password"), role="student"),
            User(name="Pastor User", email="pastor@example.com", 
                 password=generate_password_hash("password"), role="pastor"),
            User(name="Housewife User", email="housewife@example.com", 
                 password=generate_password_hash("password"), role="housewife"),
            User(name="Techie User", email="techie@example.com", 
                 password=generate_password_hash("password"), role="techie"),
        ]
        
        for user in users:
            db.session.add(user)
            
        # Add sample items
        items = [
            # Student items
            Item(title="Study Guide: Effective Note-Taking", 
                 description="Learn how to take comprehensive notes that help you retain information better. This guide covers various techniques like Cornell notes, mind mapping, and more.", 
                 tags="education,study,notes,academic", 
                 category="student"),
            Item(title="Time Management for Students", 
                 description="Master the art of balancing academics, social life, and rest with these proven time management techniques designed specifically for students.", 
                 tags="productivity,time-management,student-life", 
                 category="student"),
            
            # Pastor items
            Item(title="Sermon Preparation Guide", 
                 description="A comprehensive guide to preparing impactful sermons that connect with your congregation on a deeper level.", 
                 tags="sermon,ministry,preparation,speaking", 
                 category="pastor"),
            Item(title="Community Outreach Strategies", 
                 description="Effective strategies for engaging with your local community and spreading your message beyond the walls of your church.", 
                 tags="outreach,community,ministry,growth", 
                 category="pastor"),
            
            # Housewife items
            Item(title="Meal Planning on a Budget", 
                 description="Learn how to create nutritious meal plans for your family while keeping costs low. Includes shopping tips and easy recipes.", 
                 tags="meal-planning,budget,cooking,family", 
                 category="housewife"),
            Item(title="Home Organization Systems", 
                 description="Create efficient organization systems throughout your home that the whole family can maintain.", 
                 tags="organization,home-management,decluttering", 
                 category="housewife"),
            
            # Techie items
            Item(title="Getting Started with Python", 
                 description="A beginner-friendly introduction to Python programming with practical examples and projects to build your skills.", 
                 tags="programming,python,coding,beginner", 
                 category="techie"),
            Item(title="Home Network Security Guide", 
                 description="Protect your digital life with this comprehensive guide to securing your home network against common threats.", 
                 tags="security,networking,privacy,protection", 
                 category="techie"),
            
            # General items
            Item(title="Mindfulness Meditation Guide", 
                 description="Introduction to mindfulness meditation practices that can help reduce stress and improve focus in your daily life.", 
                 tags="meditation,mindfulness,stress-reduction,wellness", 
                 category="general"),
            Item(title="Financial Planning Basics", 
                 description="Learn the fundamentals of personal finance management, from budgeting to saving for retirement.", 
                 tags="finance,planning,budget,saving", 
                 category="general"),
        ]
        
        for item in items:
            db.session.add(item)
            
        db.session.commit()
        print("Sample data added Successfully!")
if __name__ == "__main__":
    add_sample_data()
