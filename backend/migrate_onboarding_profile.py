"""
Database migration script to add onboarding and profile fields to UserProfile table.
"""
from sqlalchemy import text
from database import engine

def migrate_onboarding_profile():
    """Add new columns to UserProfile table for onboarding and comprehensive profile."""
    print("Migrating UserProfile table for onboarding...")
    
    with engine.connect() as conn:
        # Check existing columns
        result = conn.execute(text("PRAGMA table_info(user_profiles)"))
        columns = [row[1] for row in result]
        
        new_columns = {
            'first_name': 'TEXT',
            'last_name': 'TEXT',
            'email': 'TEXT',
            'mobile_phone': 'TEXT',
            'date_of_birth': 'TEXT',
            'preferred_language': 'TEXT',
            'about': 'TEXT',
            'projects': 'JSON',
            'certifications': 'TEXT'
        }
        
        for column_name, column_type in new_columns.items():
            if column_name not in columns:
                print(f"Adding {column_name} column...")
                try:
                    conn.execute(text(f"ALTER TABLE user_profiles ADD COLUMN {column_name} {column_type}"))
                    conn.commit()
                    print(f"✅ Added {column_name} column")
                except Exception as e:
                    print(f"⚠️ Error adding {column_name}: {e}")
            else:
                print(f"✅ {column_name} column already exists")
        
        # Update skills column type if needed (it should already be JSON, but we'll check)
        # Note: SQLite doesn't enforce types strictly, so this is mainly for documentation
    
    print("✅ UserProfile migration complete!")

if __name__ == "__main__":
    migrate_onboarding_profile()

