"""
Database migration script for Job Application System.

This script creates all the new tables for the job application system.
Run this after adding the new models to ensure the database schema is up to date.

Usage:
    python migrate_job_application_db.py
"""

from database import init_db, engine, Base
from models import (
    User, Session, Message,
    UserProfile, CVTemplate, CV, JobDescription, 
    JobAnalysis, DocumentTemplate, GeneratedDocument
)
import sys

def migrate_database():
    """Create all database tables."""
    print("\n" + "="*60)
    print("Job Application System - Database Migration")
    print("="*60)
    
    try:
        # Create all tables
        print("\n📊 Creating database tables...")
        Base.metadata.create_all(bind=engine)
        
        print("\n✅ Migration completed successfully!")
        print("\nCreated tables:")
        print("  - user_profiles")
        print("  - cv_templates")
        print("  - cvs")
        print("  - job_descriptions")
        print("  - job_analyses")
        print("  - document_templates")
        print("  - generated_documents")
        print("\n" + "="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during migration: {e}")
        print("\n" + "="*60 + "\n")
        sys.exit(1)

if __name__ == "__main__":
    migrate_database()

