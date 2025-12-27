from app import db
from datetime import datetime

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default='pending', nullable=False)  # pending, in_progress, completed
    priority = db.Column(db.String(20), default='medium', nullable=False)  # low, medium, high
    due_date = db.Column(db.DateTime, nullable=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    collaborators = db.relationship('TaskCollaborator', backref='task', lazy=True, cascade='all, delete-orphan')
    
    def can_view(self, user_id):
        """Check if user can view this task (Owner or Collaborator/Viewer)"""
        if self.owner_id == user_id:
            return True
        return any(tc.user_id == user_id for tc in self.collaborators)
    
    def can_edit(self, user_id):
        """Check if user can edit this task (Owner or Collaborator)"""
        if self.owner_id == user_id:
            return True
        collaborator = TaskCollaborator.query.filter_by(task_id=self.id, user_id=user_id).first()
        return collaborator and collaborator.role == 'collaborator'
    
    def can_delete(self, user_id):
        """Check if user can delete this task (Owner only)"""
        return self.owner_id == user_id
    
    def to_dict(self, include_collaborators=True):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'owner_id': self.owner_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'due_date': self.due_date.isoformat() if self.due_date else None
        }
        if include_collaborators:
            data['collaborators'] = [c.to_dict() for c in self.collaborators]
        return data
    
    def __repr__(self):
        return f'<Task {self.title}>'
