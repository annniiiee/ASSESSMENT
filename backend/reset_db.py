#!/usr/bin/env python
"""
Script to reset the database and recreate tables with RBAC support
"""
import os
import sys
from app import create_app, db

def reset_database():
    """Delete and recreate the database"""
    app = create_app()
    
    with app.app_context():
        # Delete all tables
        db.drop_all()
        print("✓ Dropped all tables")
        
        # Create all tables
        db.create_all()
        print("✓ Created all tables with RBAC support")
        
        # Verify tables exist
        from app.models import User, Task, TaskCollaborator
        print("\n✓ Database schema:")
        print(f"  - Users table: {User.__tablename__}")
        print(f"  - Tasks table: {Task.__tablename__}")
        print(f"  - TaskCollaborators table: {TaskCollaborator.__tablename__}")
        
        print("\n✓ Database reset complete!")
        print("\nNew tables created:")
        print("  - users (id, username, email, password_hash, full_name, is_active, created_at, updated_at)")
        print("  - tasks (id, title, description, status, priority, owner_id, created_at, updated_at, due_date)")
        print("  - task_collaborators (id, task_id, user_id, role, added_at)")

if __name__ == '__main__':
    try:
        reset_database()
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
