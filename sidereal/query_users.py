from app import app
from models import User, db

def list_users():
    with app.app_context():
        users = User.query.all()
        print("\nUser Credentials in Database:")
        print("-" * 80)
        print(f"{'ID':<5} {'Name':<20} {'Email':<30} {'Role':<15} {'Password Hash (partial)'}")
        print("-" * 80)
        for user in users:
            
            password_preview = user.password[:20] + "..." if user.password else "None"
            print(f"{user.id:<5} {user.name:<20} {user.email:<30} {user.role:<15} {password_preview}")
        print("-" * 80)

if __name__ == "__main__":
    list_users()