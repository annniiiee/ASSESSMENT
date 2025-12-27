from app import db
from datetime import datetime

class TaskCollaborator(db.Model):
    __tablename__ = 'task_collaborators'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    role = db.Column(db.String(20), default='viewer', nullable=False)  # collaborator, viewer
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('task_id', 'user_id', name='unique_task_user'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'user_id': self.user_id,
            'username': self.user.username,
            'role': self.role,
            'added_at': self.added_at.isoformat()
        }
    
    def __repr__(self):
        return f'<TaskCollaborator task_id={self.task_id} user_id={self.user_id} role={self.role}>'
