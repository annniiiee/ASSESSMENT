from flask import Blueprint, request, jsonify
from app import db
from app.models import Task, User, TaskCollaborator
from app.routes.auth import token_required
from app.middleware.rbac import check_task_access
from datetime import datetime
import jwt
import os

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')

def get_current_user_id():
    """Extract user ID from JWT token"""
    token = request.headers.get('Authorization')
    if not token:
        return None
    try:
        token = token.split(' ')[1] if token.startswith('Bearer ') else token
        payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY', 'your-secret-key'), algorithms=['HS256'])
        return payload.get('user_id')
    except:
        return None

@tasks_bp.route('/', methods=['GET'])
@token_required
def get_tasks(current_user):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status', None)
    priority = request.args.get('priority', None)
    
    # Get owned tasks
    owned_query = Task.query.filter_by(owner_id=current_user.id)
    
    if status:
        owned_query = owned_query.filter_by(status=status)
    if priority:
        owned_query = owned_query.filter_by(priority=priority)
    
    # Get collaborated tasks
    collaborated_task_ids = db.session.query(TaskCollaborator.task_id).filter_by(user_id=current_user.id).all()
    collaborated_query = Task.query.filter(Task.id.in_([t[0] for t in collaborated_task_ids]))
    
    if status:
        collaborated_query = collaborated_query.filter_by(status=status)
    if priority:
        collaborated_query = collaborated_query.filter_by(priority=priority)
    
    # Combine both queries
    owned_tasks = owned_query.all()
    collaborated_tasks = collaborated_query.all()
    all_tasks = owned_tasks + collaborated_tasks
    
    # Manual pagination
    total = len(all_tasks)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_tasks = all_tasks[start:end]
    pages = (total + per_page - 1) // per_page
    
    return jsonify({
        'tasks': [task.to_dict() for task in paginated_tasks],
        'total': total,
        'pages': pages,
        'current_page': page
    }), 200

@tasks_bp.route('/<int:task_id>', methods=['GET'])
@token_required
@check_task_access(action='view')
def get_task(current_user, task_id):
    task = Task.query.get(task_id)
    return jsonify(task.to_dict()), 200

@tasks_bp.route('/', methods=['POST'])
@token_required
def create_task(current_user):
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': 'Title is required'}), 400
    
    task = Task(
        title=data['title'],
        description=data.get('description'),
        status=data.get('status', 'pending'),
        priority=data.get('priority', 'medium'),
        owner_id=current_user.id
    )
    
    if data.get('due_date'):
        try:
            task.due_date = datetime.fromisoformat(data['due_date'])
        except ValueError:
            return jsonify({'error': 'Invalid due_date format'}), 400
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'message': 'Task created successfully',
        'task': task.to_dict()
    }), 201

@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@token_required
@check_task_access(action='edit')
def update_task(current_user, task_id):
    task = Task.query.get(task_id)
    
    data = request.get_json()
    
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'status' in data:
        task.status = data['status']
    if 'priority' in data:
        task.priority = data['priority']
    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.fromisoformat(data['due_date'])
            except ValueError:
                return jsonify({'error': 'Invalid due_date format'}), 400
        else:
            task.due_date = None
    
    db.session.commit()
    
    return jsonify({
        'message': 'Task updated successfully',
        'task': task.to_dict()
    }), 200

@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@token_required
@check_task_access(action='delete')
def delete_task(current_user, task_id):
    task = Task.query.get(task_id)
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'}), 200

# ==================== Collaborator Management ====================

@tasks_bp.route('/<int:task_id>/collaborators', methods=['GET'])
@token_required
@check_task_access(action='view')
def get_collaborators(current_user, task_id):
    """Get all collaborators of a task"""
    task = Task.query.get(task_id)
    
    collaborators_data = []
    # Add owner
    collaborators_data.append({
        'id': task.owner.id,
        'username': task.owner.username,
        'role': 'owner',
        'added_at': task.created_at.isoformat()
    })
    # Add other collaborators
    collaborators_data.extend([c.to_dict() for c in task.collaborators])
    
    return jsonify({
        'task_id': task_id,
        'collaborators': collaborators_data
    }), 200

@tasks_bp.route('/<int:task_id>/collaborators', methods=['POST'])
@token_required
@check_task_access(action='edit')
def add_collaborator(current_user, task_id):
    """Add collaborator to task (Owner only)"""
    task = Task.query.get(task_id)
    
    if task.owner_id != current_user.id:
        return jsonify({'error': 'Only owner can add collaborators'}), 403
    
    data = request.get_json()
    collaborator_id = data.get('user_id')
    role = data.get('role', 'viewer')  # collaborator or viewer
    
    # Validate role
    if role not in ['collaborator', 'viewer']:
        return jsonify({'error': 'Role must be either "collaborator" or "viewer"'}), 400
    
    # Check if user exists
    user = User.query.get(collaborator_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Check if already a collaborator
    existing = TaskCollaborator.query.filter_by(task_id=task_id, user_id=collaborator_id).first()
    if existing:
        return jsonify({'error': 'User is already a collaborator'}), 409
    
    # Cannot add owner as collaborator
    if collaborator_id == task.owner_id:
        return jsonify({'error': 'Owner cannot be added as collaborator'}), 400
    
    collaborator = TaskCollaborator(
        task_id=task_id,
        user_id=collaborator_id,
        role=role
    )
    
    db.session.add(collaborator)
    db.session.commit()
    
    return jsonify({
        'message': 'Collaborator added successfully',
        'collaborator': collaborator.to_dict()
    }), 201

@tasks_bp.route('/<int:task_id>/collaborators/<int:collaborator_id>', methods=['PUT'])
@token_required
@check_task_access(action='edit')
def update_collaborator_role(current_user, task_id, collaborator_id):
    """Update collaborator role (Owner only)"""
    task = Task.query.get(task_id)
    
    if task.owner_id != current_user.id:
        return jsonify({'error': 'Only owner can update collaborator roles'}), 403
    
    data = request.get_json()
    new_role = data.get('role')
    
    if new_role not in ['collaborator', 'viewer']:
        return jsonify({'error': 'Role must be either "collaborator" or "viewer"'}), 400
    
    collaborator = TaskCollaborator.query.filter_by(task_id=task_id, user_id=collaborator_id).first()
    if not collaborator:
        return jsonify({'error': 'Collaborator not found'}), 404
    
    collaborator.role = new_role
    db.session.commit()
    
    return jsonify({
        'message': 'Collaborator role updated successfully',
        'collaborator': collaborator.to_dict()
    }), 200

@tasks_bp.route('/<int:task_id>/collaborators/<int:collaborator_id>', methods=['DELETE'])
@token_required
@check_task_access(action='edit')
def remove_collaborator(current_user, task_id, collaborator_id):
    """Remove collaborator from task (Owner only)"""
    task = Task.query.get(task_id)
    
    if task.owner_id != current_user.id:
        return jsonify({'error': 'Only owner can remove collaborators'}), 403
    
    collaborator = TaskCollaborator.query.filter_by(task_id=task_id, user_id=collaborator_id).first()
    
    if not collaborator:
        return jsonify({'error': 'Collaborator not found'}), 404
    
    db.session.delete(collaborator)
    db.session.commit()
    
    return jsonify({'message': 'Collaborator removed successfully'}), 200
