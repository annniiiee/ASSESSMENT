"""
Test RBAC functionality
"""
import pytest
import json
from app import create_app, db
from app.models import User, Task, TaskCollaborator

@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def users(app):
    """Create test users"""
    with app.app_context():
        user1 = User(username='owner', email='owner@test.com', full_name='Task Owner')
        user1.set_password('password123')
        
        user2 = User(username='collaborator', email='collab@test.com', full_name='Collaborator')
        user2.set_password('password123')
        
        user3 = User(username='viewer', email='viewer@test.com', full_name='Viewer')
        user3.set_password('password123')
        
        db.session.add_all([user1, user2, user3])
        db.session.commit()
        
        return {
            'owner': user1,
            'collaborator': user2,
            'viewer': user3
        }

def get_token(client, username, password):
    """Helper to get JWT token"""
    response = client.post('/api/auth/login', json={
        'username': username,
        'password': password
    })
    return response.get_json()['token']

# ============ OWNER ROLE TESTS ============

def test_owner_can_create_task(client, users):
    """Owner can create their own task"""
    token = get_token(client, 'owner', 'password123')
    
    response = client.post(
        '/api/tasks/',
        json={
            'title': 'My Task',
            'description': 'Task description',
            'priority': 'high'
        },
        headers={'Authorization': f'Bearer {token}'}
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['task']['title'] == 'My Task'
    assert data['task']['owner_id'] == users['owner'].id

def test_owner_can_edit_own_task(client, users):
    """Owner can edit their own task"""
    token = get_token(client, 'owner', 'password123')
    
    # Create task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Original Title'},
        headers={'Authorization': f'Bearer {token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Edit task
    edit_response = client.put(
        f'/api/tasks/{task_id}',
        json={'title': 'Updated Title'},
        headers={'Authorization': f'Bearer {token}'}
    )
    
    assert edit_response.status_code == 200
    assert edit_response.get_json()['task']['title'] == 'Updated Title'

def test_owner_can_delete_own_task(client, users):
    """Owner can delete their own task"""
    token = get_token(client, 'owner', 'password123')
    
    # Create task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Task to Delete'},
        headers={'Authorization': f'Bearer {token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Delete task
    delete_response = client.delete(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {token}'}
    )
    
    assert delete_response.status_code == 200

def test_owner_can_add_collaborators(client, users):
    """Owner can add collaborators to their task"""
    token = get_token(client, 'owner', 'password123')
    
    # Create task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Shared Task'},
        headers={'Authorization': f'Bearer {token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Add collaborator
    add_response = client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={
            'user_id': users['collaborator'].id,
            'role': 'collaborator'
        },
        headers={'Authorization': f'Bearer {token}'}
    )
    
    assert add_response.status_code == 201
    assert add_response.get_json()['collaborator']['role'] == 'collaborator'

# ============ COLLABORATOR ROLE TESTS ============

def test_collaborator_can_view_shared_task(client, users):
    """Collaborator can view task they're added to"""
    owner_token = get_token(client, 'owner', 'password123')
    collab_token = get_token(client, 'collaborator', 'password123')
    
    # Create task as owner
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Shared Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Add collaborator
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['collaborator'].id, 'role': 'collaborator'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Collaborator views task
    view_response = client.get(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {collab_token}'}
    )
    
    assert view_response.status_code == 200

def test_collaborator_can_edit_shared_task(client, users):
    """Collaborator can edit task they're added to"""
    owner_token = get_token(client, 'owner', 'password123')
    collab_token = get_token(client, 'collaborator', 'password123')
    
    # Create and share task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Original'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['collaborator'].id, 'role': 'collaborator'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Collaborator edits
    edit_response = client.put(
        f'/api/tasks/{task_id}',
        json={'title': 'Updated by Collaborator'},
        headers={'Authorization': f'Bearer {collab_token}'}
    )
    
    assert edit_response.status_code == 200
    assert edit_response.get_json()['task']['title'] == 'Updated by Collaborator'

def test_collaborator_cannot_delete_task(client, users):
    """Collaborator cannot delete task (only owner can)"""
    owner_token = get_token(client, 'owner', 'password123')
    collab_token = get_token(client, 'collaborator', 'password123')
    
    # Create and share task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['collaborator'].id, 'role': 'collaborator'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Collaborator tries to delete
    delete_response = client.delete(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {collab_token}'}
    )
    
    assert delete_response.status_code == 403

# ============ VIEWER ROLE TESTS ============

def test_viewer_can_view_task(client, users):
    """Viewer can view task they're added to"""
    owner_token = get_token(client, 'owner', 'password123')
    viewer_token = get_token(client, 'viewer', 'password123')
    
    # Create and share task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Shared Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['viewer'].id, 'role': 'viewer'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Viewer views task
    view_response = client.get(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {viewer_token}'}
    )
    
    assert view_response.status_code == 200

def test_viewer_cannot_edit_task(client, users):
    """Viewer cannot edit task (read-only)"""
    owner_token = get_token(client, 'owner', 'password123')
    viewer_token = get_token(client, 'viewer', 'password123')
    
    # Create and share task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Shared Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['viewer'].id, 'role': 'viewer'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Viewer tries to edit
    edit_response = client.put(
        f'/api/tasks/{task_id}',
        json={'title': 'Updated'},
        headers={'Authorization': f'Bearer {viewer_token}'}
    )
    
    assert edit_response.status_code == 403

def test_viewer_cannot_delete_task(client, users):
    """Viewer cannot delete task"""
    owner_token = get_token(client, 'owner', 'password123')
    viewer_token = get_token(client, 'viewer', 'password123')
    
    # Create and share task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Shared Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['viewer'].id, 'role': 'viewer'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Viewer tries to delete
    delete_response = client.delete(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {viewer_token}'}
    )
    
    assert delete_response.status_code == 403

# ============ UNAUTHORIZED ACCESS TESTS ============

def test_unauthorized_user_cannot_view_task(client, users):
    """User not invited cannot view task"""
    owner_token = get_token(client, 'owner', 'password123')
    other_token = get_token(client, 'viewer', 'password123')
    
    # Create task (without adding viewer)
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Private Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Viewer tries to view
    view_response = client.get(
        f'/api/tasks/{task_id}',
        headers={'Authorization': f'Bearer {other_token}'}
    )
    
    assert view_response.status_code == 403

def test_user_gets_only_their_tasks(client, users):
    """User only sees their own and shared tasks"""
    owner_token = get_token(client, 'owner', 'password123')
    other_token = get_token(client, 'collaborator', 'password123')
    
    # Owner creates task
    create_response = client.post(
        '/api/tasks/',
        json={'title': 'Owner Task'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    task_id = create_response.get_json()['task']['id']
    
    # Collaborator tries to list tasks (should not see owner's task)
    list_response = client.get(
        '/api/tasks/',
        headers={'Authorization': f'Bearer {other_token}'}
    )
    
    assert list_response.status_code == 200
    tasks = list_response.get_json()['tasks']
    assert len(tasks) == 0
    
    # Share task with collaborator
    client.post(
        f'/api/tasks/{task_id}/collaborators',
        json={'user_id': users['collaborator'].id, 'role': 'collaborator'},
        headers={'Authorization': f'Bearer {owner_token}'}
    )
    
    # Now collaborator should see the task
    list_response = client.get(
        '/api/tasks/',
        headers={'Authorization': f'Bearer {other_token}'}
    )
    
    assert list_response.status_code == 200
    tasks = list_response.get_json()['tasks']
    assert len(tasks) == 1
    assert tasks[0]['title'] == 'Owner Task'
