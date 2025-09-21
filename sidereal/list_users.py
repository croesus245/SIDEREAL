from app import app
from models import User

def list_all_users():
    with app.app_context():
        users = User.query.all()
        
        print("\nUser Accounts in Databa\kmse:")
        print("-" * 80)
        print(f"{'ID':<5} {'Name':<20} {'Email':<30} {'Role':<15}")
        print("-" * 80)
        
        for user in users:
            print(f"{user.id:<5} {user.name[:19]:<20} {user.email[:29]:<30} {user.role:<15}")
        
        print("-" * 80)

if __name__ == "__main__":
    list_all_users() 