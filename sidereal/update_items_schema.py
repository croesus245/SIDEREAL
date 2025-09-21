from app import app, db
from sqlalchemy import text

with app.app_context():
    with db.engine.connect() as conn:
        conn.execute(text("ALTER TABLE items ADD COLUMN image_url VARCHAR(200) NULL"))
        conn.commit()
    print("✅ Items table schema updated successfully")