"""
Database migration script to add missing columns to existing database.
"""
from sqlalchemy import text
from database import engine

def migrate_database():
    """Add missing columns to existing database."""
    print("Migrating database...")
    
    with engine.connect() as conn:
        # Check if password_hash column exists
        result = conn.execute(text("PRAGMA table_info(users)"))
        columns = [row[1] for row in result]
        
        if 'password_hash' not in columns:
            print("Adding password_hash column...")
            conn.execute(text("ALTER TABLE users ADD COLUMN password_hash TEXT"))
            conn.commit()
            print("✅ Added password_hash column")
        else:
            print("✅ password_hash column already exists")
        
        if 'is_verified' not in columns:
            print("Adding is_verified column...")
            conn.execute(text("ALTER TABLE users ADD COLUMN is_verified BOOLEAN DEFAULT 0"))
            conn.commit()
            print("✅ Added is_verified column")
        else:
            print("✅ is_verified column already exists")
    
    print("✅ Database migration complete!")

if __name__ == "__main__":
    migrate_database()

