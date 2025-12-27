import React, { useState } from 'react';
import { taskAPI } from '../services/api';
import '../styles/TaskCard.css';

function TaskCard({ task, currentUser, onTaskDeleted, onTaskUpdated }) {
  const [isEditing, setIsEditing] = useState(false);
  const [editData, setEditData] = useState(task);
  const [loading, setLoading] = useState(false);
  const [showCollaborators, setShowCollaborators] = useState(false);
  const [newCollaboratorId, setNewCollaboratorId] = useState('');
  const [newCollaboratorRole, setNewCollaboratorRole] = useState('viewer');

  // Determine current user's role for this task
  const isOwner = task.owner_id === currentUser.id;
  const collaboratorRole = task.collaborators?.find(c => c.user_id === currentUser.id)?.role;
  const userRole = isOwner ? 'owner' : collaboratorRole || 'viewer';

  // Determine permissions
  const canEdit = isOwner || collaboratorRole === 'collaborator';
  const canDelete = isOwner;
  const canManageCollaborators = isOwner;

  const handleEdit = (e) => {
    e.preventDefault();
    updateTask();
  };

  const updateTask = async () => {
    setLoading(true);
    try {
      await taskAPI.updateTask(task.id, editData);
      setIsEditing(false);
      onTaskUpdated();
    } catch (error) {
      alert('Failed to update task: ' + error.response?.data?.error);
    } finally {
      setLoading(false);
    }
  };

  const deleteTask = async () => {
    if (window.confirm('Are you sure you want to delete this task?')) {
      try {
        await taskAPI.deleteTask(task.id);
        onTaskDeleted();
      } catch (error) {
        alert('Failed to delete task: ' + error.response?.data?.error);
      }
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setEditData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const addCollaborator = async () => {
    if (!newCollaboratorId) {
      alert('Please select a user');
      return;
    }

    try {
      await taskAPI.addCollaborator(task.id, {
        user_id: parseInt(newCollaboratorId),
        role: newCollaboratorRole,
      });
      alert('Collaborator added successfully!');
      setNewCollaboratorId('');
      setNewCollaboratorRole('viewer');
      onTaskUpdated();
    } catch (error) {
      alert('Error: ' + error.response?.data?.error);
    }
  };

  const removeCollaborator = async (collaboratorId) => {
    if (window.confirm('Remove this collaborator?')) {
      try {
        await taskAPI.removeCollaborator(task.id, collaboratorId);
        alert('Collaborator removed');
        onTaskUpdated();
      } catch (error) {
        alert('Error: ' + error.response?.data?.error);
      }
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high':
        return 'priority-high';
      case 'medium':
        return 'priority-medium';
      case 'low':
        return 'priority-low';
      default:
        return '';
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'completed':
        return 'status-completed';
      case 'in_progress':
        return 'status-in-progress';
      case 'pending':
        return 'status-pending';
      default:
        return '';
    }
  };

  if (isEditing) {
    return (
      <form className="task-card editing" onSubmit={handleEdit}>
        <input
          type="text"
          name="title"
          value={editData.title}
          onChange={handleInputChange}
          required
        />
        <textarea
          name="description"
          value={editData.description || ''}
          onChange={handleInputChange}
        />
        <select
          name="status"
          value={editData.status}
          onChange={handleInputChange}
        >
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
        </select>
        <select
          name="priority"
          value={editData.priority}
          onChange={handleInputChange}
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
        <div className="task-actions">
          <button type="submit" disabled={loading} className="btn-small">
            Save
          </button>
          <button
            type="button"
            onClick={() => setIsEditing(false)}
            className="btn-small btn-secondary"
          >
            Cancel
          </button>
        </div>
      </form>
    );
  }

  return (
    <div className="task-card">
      <div className="task-header">
        <h3>{task.title}</h3>
        <div className="task-badges">
          <span className={`badge role-badge ${isOwner ? 'owner' : collaboratorRole}`}>
            {userRole.toUpperCase()}
          </span>
          <span className={`badge ${getPriorityColor(task.priority)}`}>
            {task.priority}
          </span>
          <span className={`badge ${getStatusBadge(task.status)}`}>
            {task.status}
          </span>
        </div>
      </div>

      {task.description && <p className="task-description">{task.description}</p>}

      {task.due_date && (
        <p className="task-due-date">
          📅 Due: {new Date(task.due_date).toLocaleString()}
        </p>
      )}

      {/* Owner Info */}
      <div className="owner-info">
        <small>👤 Owner: {task.owner?.username || 'Unknown'}</small>
      </div>

      {/* Collaborators Section */}
      {(task.collaborators || []).length > 0 && (
        <div className="collaborators-section">
          <h4>👥 Shared With ({task.collaborators.length})</h4>
          <div className="collaborators-list">
            {task.collaborators.map((collab) => (
              <div key={collab.id} className="collaborator-item">
                <span>
                  <strong>{collab.username}</strong>
                  <span className="collab-role">({collab.role})</span>
                </span>
                {canManageCollaborators && (
                  <button
                    onClick={() => removeCollaborator(collab.user_id)}
                    className="btn-remove"
                    title="Remove collaborator"
                  >
                    ✕
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Task Actions */}
      <div className="task-actions">
        {canEdit && (
          <button onClick={() => setIsEditing(true)} className="btn-small">
            ✏️ Edit
          </button>
        )}

        {canDelete && (
          <button onClick={deleteTask} className="btn-small btn-danger">
            🗑️ Delete
          </button>
        )}

        {canManageCollaborators && (
          <button
            onClick={() => setShowCollaborators(!showCollaborators)}
            className="btn-small btn-primary"
          >
            👥 Add Collaborator
          </button>
        )}

        {!canManageCollaborators && !canEdit && (
          <span className="read-only-notice">📖 Read-Only Access</span>
        )}
      </div>

      {/* Add Collaborator Form */}
      {showCollaborators && canManageCollaborators && (
        <div className="add-collaborator-form">
          <h4>Share Task</h4>
          <p className="form-help">Add team members to this task</p>
          
          <div className="form-group">
            <label>User:</label>
            <input
              type="number"
              placeholder="Enter user ID"
              value={newCollaboratorId}
              onChange={(e) => setNewCollaboratorId(e.target.value)}
            />
            <small>You can find user IDs in the Users section</small>
          </div>

          <div className="form-group">
            <label>Permission:</label>
            <select
              value={newCollaboratorRole}
              onChange={(e) => setNewCollaboratorRole(e.target.value)}
            >
              <option value="viewer">👁️ Viewer (Read Only)</option>
              <option value="collaborator">✏️ Collaborator (Can Edit)</option>
            </select>
            <small>
              Viewers can only see the task. Collaborators can edit it too.
            </small>
          </div>

          <div className="form-actions">
            <button onClick={addCollaborator} className="btn-small btn-primary">
              ✓ Add Collaborator
            </button>
            <button
              onClick={() => setShowCollaborators(false)}
              className="btn-small btn-secondary"
            >
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default TaskCard;
