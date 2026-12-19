
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

load_dotenv()

# Database credentials
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# Validate configuration
if not all([DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME]):
    raise ValueError("Missing MySQL configuration in .env")

# Build database URL safely
database_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT),
    database=DB_NAME
)

# Create engine
engine = create_engine(database_url)

try:
    with engine.connect() as connection:

        print("MySQL connected successfully!")

        # Execute SQL query
        query = text("SELECT * FROM employees")

        result = connection.execute(query)

        # Fetch all records
        employees = result.fetchall()

        print("\nEmployee Records:")

        for employee in employees:
            print(employee)

except Exception as e:
    print("Database error:", e)

finally:
    engine.dispose()
