import pymysql # type: ignore
from config import Config

def test_connection():
    try:
        # Extract connection details from Config
        uri = Config.SQLALCHEMY_DATABASE_URI
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='@MySql_001',
            database='sidereal'
        )
        print("✅ Successfully connected to MySQL!")
        
        # Test database access
        with connection.cursor() as cursor:
            cursor.execute('SHOW TABLES')
            tables = cursor.fetchall()
            print(f"Found tables: {tables}")
            
        connection.close()
        
    except Exception as e:
        print(f"❌ Error connecting to MySQL: {e}")

if __name__ == "__main__":
    test_connection()