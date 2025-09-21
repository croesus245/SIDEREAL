from models import db, Item
from app import app

sample_items = [
    Item(
        title="Nigerian Student Scholarship",
        description="Apply for scholarships available to Nigerian students.",
        tags="scholarship,student,education",
        category="student"
    ),
    Item(
        title="Sunday Sermon: Faith & Hope",
        description="Weekly sermon for pastors and faith leaders.",
        tags="sermon,faith,pastor",
        category="pastor"
    ),
    Item(
        title="Easy Jollof Rice Recipe",
        description="A simple recipe for housewives and food lovers.",
        tags="recipe,food,housewife",
        category="housewife"
    ),
    Item(
        title="Tech Hackathon 2025",
        description="Join the biggest hackathon for Nigerian techies.",
        tags="hackathon,tech,developer",
        category="techie"
    ),
    Item(
        title="General Job Opportunities",
        description="Latest job openings for all roles.",
        tags="job,career,general",
        category="general"
    ),
]

with app.app_context():
    db.session.bulk_save_objects(sample_items)
    db.session.commit()
    print("Sample items seeded!")