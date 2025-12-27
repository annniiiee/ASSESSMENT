#!/usr/bin/env python
"""
Script to create multiple test users and sample tasks for development
"""
import os
import sys
from app import create_app, db
from app.models import User, Task, TaskCollaborator
from datetime import datetime, timedelta

def create_test_data():
    """Create test users and tasks in the database"""
    app = create_app()
    
    with app.app_context():
        # Clear existing data
        TaskCollaborator.query.delete()
        Task.query.delete()
        User.query.delete()
        db.session.commit()
        print("✓ Cleared existing data")
        
        # Create test users
        users = []
        user_data = [
            {'username': 'alice', 'email': 'alice@example.com', 'full_name': 'Alice Smith', 'password': 'alice123'},
            {'username': 'bob', 'email': 'bob@example.com', 'full_name': 'Bob Johnson', 'password': 'bob123'},
            {'username': 'charlie', 'email': 'charlie@example.com', 'full_name': 'Charlie Brown', 'password': 'charlie123'},
        ]
        
        for data in user_data:
            user = User(
                username=data['username'],
                email=data['email'],
                full_name=data['full_name'],
                is_active=True
            )
            user.set_password(data['password'])
            db.session.add(user)
        
        db.session.commit()
        print("✓ Created 3 test users:")
        
        # Fetch created users
        users = User.query.all()
        for user in users:
            print(f"  - {user.username} (ID: {user.id}, Email: {user.email})")
        
        # Create sample tasks
        alice = users[0]
        bob = users[1]
        charlie = users[2]
        
        task1 = Task(
            title='Build authentication system',
            description='Implement JWT-based authentication',
            status='in_progress',
            priority='high',
            owner_id=alice.id,
            due_date=datetime.utcnow() + timedelta(days=7)
        )
        
        task2 = Task(
            title='Design database schema',
            description='Create ERD for the application',
            status='completed',
            priority='high',
            owner_id=bob.id,
            due_date=datetime.utcnow() + timedelta(days=3)
        )
        
        task3 = Task(
            title='Implement React components',
            description='Create reusable React components',
            status='in_progress',
            priority='medium',
            owner_id=charlie.id,
            due_date=datetime.utcnow() + timedelta(days=10)
        )
        
        db.session.add_all([task1, task2, task3])
        db.session.commit()
        print("\n✓ Created 3 sample tasks")
        
        # Create collaborator relationships
        collab1 = TaskCollaborator(
            task_id=task1.id,
            user_id=bob.id,
            role='collaborator'
        )
        
        collab2 = TaskCollaborator(
            task_id=task1.id,
            user_id=charlie.id,
            role='viewer'
        )
        
        collab3 = TaskCollaborator(
            task_id=task2.id,
            user_id=alice.id,
            role='collaborator'
        )
        
        db.session.add_all([collab1, collab2, collab3])
        db.session.commit()
        print("\n✓ Created collaborator relationships")
        print("\n✓ Test data setup complete!")
        print("\nLogin credentials:")
        for data in user_data:
            print(f"  - Username: {data['username']}, Password: {data['password']}")

if __name__ == '__main__':
    try:
        create_test_data()
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
