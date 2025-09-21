from app import app
from models import db
from sqlalchemy import text

def update_database_schema():
    with app.app_context():
        # Use the newer SQLAlchemy syntax for executing SQL
        with db.engine.connect() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN interests TEXT NULL"))
            conn.commit()
        print("✅ Database schema updated successfully")

if __name__ == "__main__":
    update_database_schema()