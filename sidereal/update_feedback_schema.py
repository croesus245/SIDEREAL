from app import app
from models import db
from sqlalchemy import text

def update_feedback_schema():
    with app.app_context():
        # Use the newer SQLAlchemy syntax for executing SQL
        with db.engine.connect() as conn:
            # Add the rating column
            conn.execute(text("ALTER TABLE feedback ADD COLUMN rating INT NULL"))
            # Add the comment column
            conn.execute(text("ALTER TABLE feedback ADD COLUMN comment TEXT NULL"))
            conn.commit()
        print("✅ Feedback table schema updated successfully")

if __name__ == "__main__":
    update_feedback_schema()