#!/usr/bin/env python
"""
Script to create a test user for development
"""
import os
import sys
from app import create_app, db
from app.models import User

def create_test_user():
    """Create a test user in the database"""
    app = create_app()
    
    with app.app_context():
        # Check if user already exists
        existing_user = User.query.filter_by(username='testuser').first()
        if existing_user:
            print("✗ User 'testuser' already exists")
            return
        
        # Create test user
        user = User(
            username='testuser',
            email='test@example.com',
            full_name='Test User',
            is_active=True
        )
        user.set_password('password123')
        
        db.session.add(user)
        db.session.commit()
        
        print("✓ Test user created successfully!")
        print(f"  Username: testuser")
        print(f"  Email: test@example.com")
        print(f"  Password: password123")
        print(f"  User ID: {user.id}")

if __name__ == '__main__':
    try:
        create_test_user()
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
