from functools import wraps
from flask import request, jsonify
from app.models import Task
import jwt
import os

def check_task_access(action='view'):
    """
    Decorator to check if user has access to a task
    action: 'view', 'edit', or 'delete'
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            task_id = kwargs.get('task_id')
            token = request.headers.get('Authorization')
            
            if not token:
                return jsonify({'error': 'Missing authorization token'}), 401
            
            try:
                token = token.split(' ')[1] if token.startswith('Bearer ') else token
                payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY', 'your-secret-key'), algorithms=['HS256'])
                user_id = payload.get('user_id')
                
                task = Task.query.get(task_id)
                if not task:
                    return jsonify({'error': 'Task not found'}), 404
                
                if action == 'view':
                    if not task.can_view(user_id):
                        return jsonify({'error': 'Access denied. You do not have permission to view this task'}), 403
                elif action == 'edit':
                    if not task.can_edit(user_id):
                        return jsonify({'error': 'Access denied. You do not have permission to edit this task'}), 403
                elif action == 'delete':
                    if not task.can_delete(user_id):
                        return jsonify({'error': 'Access denied. Only owner can delete this task'}), 403
                
                return f(*args, **kwargs)
            except jwt.InvalidTokenError:
                return jsonify({'error': 'Invalid token'}), 401
            except Exception as e:
                return jsonify({'error': str(e)}), 401
        return decorated_function
    return decorator
