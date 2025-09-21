from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
from models import db, User
import pymysql
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
try:
    db.init_app(app)
    print("✅ Database connection successful")
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    raise

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

# Import and register blueprints
from routes.auth import auth_bp
from routes.recommender import recommender_bp
from routes.profile import profile_bp
from routes.admin import admin_bp
from routes.item import item_bp
from routes.main import main_bp
from routes.search import search_bp
from routes.dashboard import dashboard_bp

app.register_blueprint(auth_bp)
app.register_blueprint(recommender_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(item_bp)
app.register_blueprint(main_bp)
app.register_blueprint(search_bp)
app.register_blueprint(dashboard_bp)

# Update the user_loader function to use the new API

@login_manager.user_loader
def load_user(user_id):
    # Replace this line:
    # return User.query.get(int(user_id))
    
    # With this:
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_global_vars():
    return {
        'app_name': 'Sidereal',
        'app_version': '1.0.0',
        'now': datetime.now()  # Add this line
    }

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)