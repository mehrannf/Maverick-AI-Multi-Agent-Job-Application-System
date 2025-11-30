"""
Database initialization script.
Run this to create the database and tables.
"""
from database import init_db, engine
from models import Base

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")
    print(f"Database file: maverick.db")

