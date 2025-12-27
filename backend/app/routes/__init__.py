from flask import Blueprint

api_bp = Blueprint('api', __name__, url_prefix='/api')

from app.routes import auth, users, tasks

api_bp.register_blueprint(auth.auth_bp)
api_bp.register_blueprint(users.users_bp)
api_bp.register_blueprint(tasks.tasks_bp)
